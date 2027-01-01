extends Node
## Sound effects, music and ambience.
##
## How loud anything plays is not decided here or in the sound files: it is read from the mix sheet, data/audio_mix.json, which
## art_src/foley/mix.py writes after measuring every file (K-weighted loudness, the measure broadcast and consoles use). The table in
## there says how loud each sound is to be heard: rewards and the player's own blows on top, the world under them, tools and stations
## under that, the interface and footsteps quietest, music and ambience as a bed beneath it all. The number a caller passes to play()
## is only "louder or softer than usual for this sound": 1.0 is not special, the sheet knows each sound's usual number.
##
## Three buses run into Master: Music, Amb and SFX. Master ends in a limiter at -1 dB, so a pile of sounds landing on the same frame
## rounds off instead of clipping. A jingle (level up, a win) dips the music under it for as long as it lasts.
const SFX_UNITY := 0.8      # where the sliders sit by default: the sheet's levels are for a player who has not touched them
const MUSIC_UNITY := 0.6
const RETRIGGER := 0.035    # the same sound asked for twice within this many seconds is played once: two copies on one frame only make it louder
var pool: Array[AudioStreamPlayer] = []
var cache := {}
var music_a: AudioStreamPlayer
var music_b: AudioStreamPlayer
var current := ""
var amb: AudioStreamPlayer
var amb_now := ""
var amb_tw: Tween
var mus_tw: Tween
var _idx := 0
var mix := {"sfx": {}, "level": {}, "music": {}, "amb": {}, "variants": {}, "duck": {}}
var last_at := {}           # sound -> when it last started (ticks, ms)
var last_take := {}         # sound -> which take was used last, so the same one does not come twice running
var duck_tw: Tween
var songs := {}             # data/songs.json: how long every song is and where its parts begin (art_src/music/render.py writes it)
var stopped := {}           # song -> where it was when it stopped (s), and when that was (ticks, ms)
var played := {}            # sound -> how many times it has been asked for (the tests read this)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 10000; process_physics_priority = 10000      # last in every frame: where the last sound came from is forgotten (see src)
	set_process(true); set_physics_process(true)
	for nm in ["Music", "Amb", "SFX"]:
		if AudioServer.get_bus_index(nm) < 0: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, nm); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	if AudioServer.get_bus_effect_count(0) == 0:
		var lim := AudioEffectHardLimiter.new(); lim.ceiling_db = -1.0; lim.pre_gain_db = 0.0; lim.release = 0.12; AudioServer.add_bus_effect(0, lim)
	if FileAccess.file_exists("res://data/audio_mix.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/audio_mix.json"))
		if d is Dictionary:
			for k in mix: mix[k] = d.get(k, {})
	if FileAccess.file_exists("res://data/songs.json"):
		var sg = JSON.parse_string(FileAccess.get_file_as_string("res://data/songs.json"))
		if sg is Dictionary: songs = sg
	for i in 24:                                                      # (1.23.0: 16. A crowd has more to say now)
		var p := AudioStreamPlayer.new(); p.bus = "SFX"; add_child(p); pool.append(p)
	music_a = AudioStreamPlayer.new(); music_b = AudioStreamPlayer.new(); music_a.bus = "Music"; music_b.bus = "Music"; add_child(music_a); add_child(music_b)
	amb = AudioStreamPlayer.new(); amb.bus = "Amb"; add_child(amb)

func _stream(file: String):
	if not cache.has(file):
		var path := "res://assets/audio/%s.wav" % file
		cache[file] = load(path) if ResourceLoader.exists(path) else null
	return cache[file]

func gain_db(name: String) -> float:
	if not mix.sfx.has(name):                                         # 0.90.0: a take asked for by its own name (water_2) plays at its sound's level, not a guess
		var cut := name.rfind("_")
		if cut > 0 and name.substr(cut + 1).is_valid_int() and mix.sfx.has(name.substr(0, cut)): return float(mix.sfx[name.substr(0, cut)])
	return float(mix.sfx.get(name, -12.0))

## Where a sound comes from. Things that make noise out in the world (a creature, a shot, a spell) say where they are before they make it (Sfx.src);
## the tamer at this screen says where they stand (Sfx.ear). A sound is full within about half a screen, fades over the next screen, and beyond that is
## not played: in a zone a thousand tiles across, a friend's fight at the far end is not heard. Anything that does not say where it is (menus, your own
## hands) is heard in full. The place is forgotten at the end of every frame.
var src := Vector2.INF
var ear := Vector2.ZERO
const NEAR := 200.0
const FAR := 520.0
func heard(vol: float) -> float:
	if src.x == INF: return vol
	var d := src.distance_to(ear)
	return 0.0 if d >= FAR else (vol if d <= NEAR else vol * (1.0 - (d - NEAR) / (FAR - NEAR)))

func play(name: String, vol := 1.0, pitch_var := 0.06, pitch := 1.0) -> void:
	## pitch: how high it is played, 1 as it was recorded (1.23.0: a bigger creature has a lower voice).
	if Net.live() and not name.begins_with("ui_") and name != "error": Net.show("sfx", src, [name, vol, pitch_var] if pitch == 1.0 else [name, vol, pitch_var, pitch])      # 1.9.0: heard by whoever else is there, from where it is
	vol = heard(vol)
	if vol <= 0.0: return
	played[name] = int(played.get(name, 0)) + 1
	var now := Time.get_ticks_msec()
	if now - int(last_at.get(name, -100000)) < int(RETRIGGER * 1000.0): return
	var file := name; var takes := int(mix.variants.get(name, 1))
	if takes > 1:                                                     # several takes of the same effect: any but the one used last
		var k := 1 + randi() % takes
		if k == int(last_take.get(name, 0)): k = 1 + k % takes
		last_take[name] = k; file = name if k == 1 else "%s_%d" % [name, k]
	var s = _stream(file)
	if s == null: return
	last_at[name] = now
	var p := pool[_idx]; _idx = (_idx + 1) % pool.size()
	p.stream = s; p.volume_db = gain_db(name) + linear_to_db(max(0.001, vol * float(G.settings.sfx) / SFX_UNITY)); p.pitch_scale = pitch * (1.0 + randf_range(-pitch_var, pitch_var)); p.play()
	if mix.duck.has(name): _duck(float(mix.duck[name]))

func _duck(secs: float) -> void:
	## Music steps back under a jingle, then comes up again.
	var bus := AudioServer.get_bus_index("Music")
	if duck_tw != null and duck_tw.is_valid(): duck_tw.kill()
	duck_tw = create_tween()
	duck_tw.tween_method(func(v: float): AudioServer.set_bus_volume_db(bus, v), AudioServer.get_bus_volume_db(bus), -7.0, 0.08)
	duck_tw.tween_interval(max(0.1, secs - 0.3))
	duck_tw.tween_method(func(v: float): AudioServer.set_bus_volume_db(bus, v), -7.0, 0.0, 0.6)

func begins(name: String, now := -1) -> float:
	## 2.3.0: where a song starts (s). Songs are four or five minutes long, and nobody would hear more than the first of them if they began again with every trip to the shop: a song
	## goes on where it stopped. Away for a moment, right there; longer, at the start of the part it was in, or of the next one if most of that had been heard. Nothing begins at the
	## ending, and a fight and the title always begin at the beginning.
	var s: Dictionary = songs.get(name, {}); var was: Array = stopped.get(name, [])
	if s.is_empty() or was.is_empty() or name.begins_with("music_boss") or name == "music_title": return 0.0
	var p := fposmod(float(was[0]), float(s.long)); var parts: Array = s.at; var i := 0
	if (Time.get_ticks_msec() if now < 0 else now) - int(was[1]) < 20000: return maxf(0.0, p - 1.0)
	while i + 1 < parts.size() and float(parts[i + 1]) <= p: i += 1
	var to := float(parts[i + 1]) if i + 1 < parts.size() else float(s.long)
	if p - float(parts[i]) > (to - float(parts[i])) * 0.5: i += 1
	return float(parts[i]) if i < parts.size() - 1 else 0.0

func music(name: String) -> void:
	if name == current: return
	if current != "" and music_a.playing: stopped[current] = [music_a.get_playback_position(), Time.get_ticks_msec()]
	current = name
	var s: AudioStream = load("res://assets/audio/%s.ogg" % name)
	if s is AudioStreamOggVorbis: s.loop = true
	if mus_tw != null and mus_tw.is_valid(): mus_tw.kill()      # 1.29.1: with two changes inside a second and a half, the end of the first one stopped the music of the second, and it stayed quiet
	var old := music_a; music_a = music_b; music_b = old
	music_a.stream = s; music_a.volume_db = -60.0; music_a.play(begins(name))
	mus_tw = create_tween().set_parallel(true)
	mus_tw.tween_property(music_a, "volume_db", _mdb(), 1.5)
	mus_tw.tween_property(old, "volume_db", -60.0, 1.5)
	mus_tw.chain().tween_callback(old.stop)

func ambience(name: String) -> void:
	## One looping bed of background sound under the music: wind, birds, surf, drips, rain.
	if name == amb_now: return
	amb_now = name
	if amb_tw != null and amb_tw.is_valid(): amb_tw.kill()
	amb_tw = create_tween(); amb_tw.tween_property(amb, "volume_db", -60.0, 0.6)
	amb_tw.tween_callback(func():
		if name == "": amb.stop(); return
		var s: AudioStream = load("res://assets/audio/%s.ogg" % name)
		if s is AudioStreamOggVorbis: s.loop = true
		amb.stream = s; amb.play())
	if name != "": amb_tw.tween_property(amb, "volume_db", _adb(), 1.0)

func _adb() -> float: return float(mix.amb.get(amb_now, -20.0)) + linear_to_db(max(0.001, float(G.settings.get("amb", 0.8)) / SFX_UNITY))      # 1.29.1: with a slider of its own
func _mdb() -> float: return float(mix.music.get(current, -16.0)) + linear_to_db(max(0.001, float(G.settings.music) / MUSIC_UNITY))
func refresh_volume() -> void:
	if music_a.playing: music_a.volume_db = _mdb()
	if amb.playing: amb.volume_db = _adb()

func _physics_process(_dt: float) -> void: src = Vector2.INF

func _process(_dt: float) -> void: src = Vector2.INF
