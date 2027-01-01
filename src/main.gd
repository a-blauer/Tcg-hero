extends Node
## Switches between the title screen and the game, and draws the mouse cursor.

var title: Control
var world: World
var hud: Hud
var cursor: Sprite2D
var loading: Control

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var cl := CanvasLayer.new(); cl.layer = 100; add_child(cl)
	cursor = Sprite2D.new(); cursor.centered = false; cursor.texture = DB.t("ui/cursor"); cl.add_child(cursor)
	if DisplayServer.get_name() != "headless": Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
	G.set_meta("aim", false)
	get_tree().set_auto_accept_quit(false)
	if OS.has_feature("arcade") or "--arcade" in OS.get_cmdline_user_args():      # the station workshop: every machine to try, and none of the game round it
		G.set_meta("bot", true); G.new_game("Workshop", "meadow", 4242, 9); var ar := Arcade.new(); ar.name = "Arcade"; add_child(ar)
		if "--arcade-peek" in OS.get_cmdline_user_args(): add_child(load("res://tests/arcade_peek.gd").new())
		return
	if OS.has_feature("yard") or "--yard" in OS.get_cmdline_user_args():      # the practice yard: every weapon and ability to try (Yard)
		G.set_meta("bot", true); G.set_meta("yard", true); G.new_game("Practice yard", "meadow", 4242, 9); await start_game(true)
		var yd := Yard.new(); yd.name = "Yard"; add_child(yd); yd.begin(self)
		if OS.has_feature("web"): await get_tree().process_frame; await get_tree().process_frame; JavaScriptBridge.eval("window.yardReady && window.yardReady()")
		if "--yard-peek" in OS.get_cmdline_user_args(): add_child(load("res://tests/yard_peek.gd").new())
		return
	show_title()
	if "--loadall" in OS.get_cmdline_user_args():
		for dir in ["res://src", "res://tests"]:
			for f in DirAccess.get_files_at(dir):
				if f.ends_with(".gd"): load(dir + "/" + f)
		get_tree().quit()
	if "--autostart" in OS.get_cmdline_user_args():
		G.new_game("Larkspur", "meadow", 4242, 9); start_game(true)
	if "--balance" in OS.get_cmdline_user_args(): add_child(load("res://tests/balance.gd").new()); return      # 1.4.0: the card ledger and the balance measures
	if "--peek" in OS.get_cmdline_user_args(): G.set_meta("bot", true); add_child(load("res://tests/peek.gd").new()); return
	if "--smoke" in OS.get_cmdline_user_args(): G.set_meta("bot", true); add_child(load("res://tests/smoke.gd").new())
	for la in OS.get_cmdline_user_args():
		if la.begins_with("--loadtest="):
			G.set_meta("bot", true); var lok := G.load_game(int(la.substr(11)))
			print("LOADTEST loaded ", lok, " version ", G.state.get("version"), " town ", G.state.get("town_name"), " buildings ", G.state.get("buildings", []).size(), " roads ", G.state.get("roads", []).size(), " cards ", G.state.get("cards", []).size(), " bag ", G.bag().items, " stock potions ", G.count("potion"), " stock kinds ", G.state.items.size())
			if lok:
				start_game(false); await get_tree().create_timer(5.0).timeout
				print("LOADTEST world running ", world != null and world.player != null, " perks ", G.state.player.perks, " day ", G.state.day, " built ", G.state.buildings.size(), " there ", world.town.nodes.size(), " out of place ", G.state.buildings.filter(func(b): return not BringIn.stands(world, b)).map(func(b): return b.type)); G.save_game()      # 1.25.1: a save opened with its stations out of sight for months, and this only counted them
				if "--shot" in OS.get_cmdline_user_args(): DirAccess.make_dir_recursive_absolute("/tmp/peek"); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/peek/loaded.png")
			get_tree().quit(); return
	if "--nethost" in OS.get_cmdline_user_args() or "--netjoin" in OS.get_cmdline_user_args(): G.set_meta("bot", true); add_child(load("res://tests/nettest.gd").new()); return
	if "--critic2" in OS.get_cmdline_user_args(): G.set_meta("bot", true); add_child(load("res://tests/critic2.gd").new()); return
	if "--critic" in OS.get_cmdline_user_args(): G.set_meta("bot", true); add_child(load("res://tests/critic.gd").new()); return
	if "--playtest" in OS.get_cmdline_user_args(): G.set_meta("bot", true); add_child(load("res://tests/playbot.gd").new())

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		if world != null and world.player != null: world.store_player(); G.save_game()
		if Net.on: Net.leave()                                         # 1.9.0: friends are told, and the router's way in is shut
		get_tree().quit()

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and (e.keycode == KEY_F11 or (e.keycode == KEY_ENTER and e.alt_pressed)):
		G.toggle_fullscreen(); get_viewport().set_input_as_handled()

func _process(_dt: float) -> void:
	var aim: bool = G.get_meta("aim", false) and world != null and not (is_instance_valid(world.player) and world.player.laying())      # (with the build menu open, the pointer is a pointer)
	cursor.texture = DB.t("ui/crosshair") if aim else DB.t("ui/cursor")
	cursor.position = get_viewport().get_mouse_position() - (Vector2(7, 7) if aim else Vector2.ZERO)

func show_title() -> void:
	if Net.on: Net.leave()                                            # leaving a shared game, or closing one
	if world != null: world.queue_free(); world = null
	if hud != null: hud.queue_free(); hud = null
	G.set_meta("aim", false); get_tree().paused = false
	title = load("res://src/title.gd").new(); title.main = self; add_child(title); Sfx.music("music_title")

func new_game_plus() -> void:
	get_tree().paused = false; hud.paused = false
	G.new_game_plus(); world.queue_free(); world = null; hud.queue_free(); hud = null
	await get_tree().process_frame
	start_game(true)

func _net_closed(why: String) -> void:
	## A shared game is over (why says how), or the line to it dropped (nothing said): then the way back in is looked for.
	var code: String = String(Net.kept.get("code", ""))
	if world != null: show_title(); await get_tree().process_frame
	if title == null: return
	if why == "" and code != "": title.back_in(code)
	else: title.say(why if why != "" else "The connection was lost.")

func start_game(first_time: bool) -> void:
	if not Net.closed.is_connected(_net_closed): Net.closed.connect(_net_closed)
	if title != null: title.queue_free(); title = null
	loading = ColorRect.new(); loading.color = Color("1e1a40"); loading.set_anchors_preset(Control.PRESET_FULL_RECT); loading.theme = DB.theme
	var cv := CutView.new(); loading.add_child(cv); cv.day = 0.0 if first_time or G.is_night() else 1.0; cv.dim = 0.0 if first_time else 0.25      # the street, and what is under it: the opening goes on from there
	var l := UIKit.label("Loading the world...", "TitleLight"); l.position = Vector2(0, 22); l.size = Vector2(640, 40); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; loading.add_child(l)      # (it stood half off the screen in the corner)
	var cl := CanvasLayer.new(); cl.layer = 50; cl.add_child(loading); add_child(cl)
	await get_tree().process_frame; await get_tree().process_frame
	world = World.new(); add_child(world)
	hud = Hud.new(); hud.world = world; world.hud = hud; add_child(hud)
	world.setup(first_time)
	if not first_time: G.apply_offline()
	if not Net.on and G.state.get("meet_open", false) and not G.has_meta("bot"): Net.meet.scout(Net.PORT); Net.host_start()      # 1.9.0: a shop left open to friends opens to them whenever it is played
	hud.setup(); G.changed.emit(); G.journal_changed.emit()
	if not first_time and int(G.state.player.get("free_reset", 0)) > 0: G.tip("armor220", "Your armor gives you abilities now. Press %s to see them. Your first stat reset is free." % G.key_name("skills")); hud.tip_now()      # 2.2.0: a hero from an older save, once, and at once
	if first_time: G.save_game(); G.tip("move", "WASD to move. Left mouse to attack."); G.tip("door", "The door at the bottom leads to the street."); G.tip("skills", "You have points to spend: press %s. Abilities come from armor, on keys 1 to 5." % G.key_name("skills")); G.tip("journal", "Your current goal is under your health bar. Press %s to see all your goals." % G.key_name("journal")); G.tip("dash", "Tap Space to dash and hold it to run. Right mouse to block."); G.tip("day", "The shop is open from %s to %s. Your bed is upstairs." % [G.clock_text(DB.SHOP_OPEN), G.clock_text(DB.SHOP_CLOSE)]); G.tip("shopmenu", "Press %s for the shop menu." % G.key_name("shop"))
	cl.queue_free()
	if first_time and int(G.state.ngplus) == 0 and not G.has_meta("bot"): hud.story(StoryCut.opening(), func(): pass, G.state.town_name)
	elif first_time and int(G.state.ngplus) > 0: G.toast.emit("New Game+ %d. Every layer is %d levels harder." % [G.state.ngplus, 4 * int(G.state.ngplus)], "star")
