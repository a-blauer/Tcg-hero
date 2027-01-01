extends Node
## Playing together. One player hosts: theirs is the save, the clock and the shop's trade. Everyone else joins that game.
##
##  - The shop is one shop. Everything in the save but each tamer's own record (level, gear, look, where they stand) is shared:
##    each game compares the shared state with what it last sent, a few times a second, and sends what changed. Counted things
##    (gold, stock, tallies) are sent as "so many more", so two people can both add at once and nothing is lost.
##  - Each island, cave and room is run by one of the players in it (the host says which: whoever was there first). That player's
##    game moves the creatures and decides what drops; the others are shown the same creatures, strike them by asking the owner,
##    and are struck by being told. When the owner leaves, another player there takes over where things stand.
##  - A joiner's own record is kept in the host's save, so they come back as they left.
##  - 1.9.0: only someone with the shop's code gets in, everything sent is locked (NetLink), and friends find each other by the code alone (NetMeet).
##  - 1.9.0: whatever a game shows or sounds out in the world is shown and sounded for everyone there (see "what is seen and heard" below, and
##    NetShow). What keeps time underground (stones, icicles, spikes) runs on one clock for all (beat). Whoever is struck decides, in their own
##    game, whether the blow found them.
const PORT := 24565
const CODE_ABC := "0123456789ABCDEFGHJKMNPQRSTVWXYZ"      # no I, L, O or U: read aloud or typed, nothing in it is mistaken for anything else
const SKIP := ["player", "guests", "seats", "saved_at", "play_time", "version", "meet", "out", "meet_open"]     # never shared: each tamer's own record, and what only the save file needs
const COUNT := ["gold", "items", "stats", "time"]                            # under these a number is added to, not replaced
signal roster                   # who is here changed
signal welcomed(new_here: bool) # the host let us in; true if this tamer has never been in this game before
signal failed(why: String)
signal closed(why: String)
var on := false
var fx_seen := {}           # the kinds of ability effect other players have shown us (for the tests)
signal finding(text: String)    # how the search for a friend's game is going
var link: NetLink               # the sealed line everything goes over (1.9.0)
var meet: NetMeet               # how friends find each other (1.9.0)
var way := ""                   # the router: "" left alone, "asking" it to open, "open" (it did: see public), "shut" (it would not)
var public := ""                # the address friends elsewhere join by, once the router has said what it is
var _upnp: UPNP; var _upnp_thread: Thread
var is_host := false
var me := 1
var uid := ""
var my_name := "Hero"
var peers := {}                 # peer id -> {"name", "uid", "av": what they last told us about themselves, "node": RemotePlayer or null, "area"}
var owners := {}                # area -> the peer who runs it
var shadow := {}                # the shared state as last sent or received
var cre := {}                   # net id -> Creature
var pik := {}                   # net id -> Pickup
var mirror := {}                # the host's townsfolk, shown here: id -> Sprite2D
var mirror_mark := {}           # 0.90.0: a mark over one of them: id -> Sprite2D
var n_id := 0
var t_ops := 0.0; var t_av := 0.0; var t_ent := 0.0; var t_rec := 0.0
# ---- what is seen and heard (1.9.0) ----
enum { OFF, HERO, WORLD, SHOP }
var air := OFF                  # whose doing the code now running is: this game's own hero, the creatures it runs, or the shop's trade. OFF: nobody else's business
var _airs: Array = []
var hushed := 0                 # above nothing: what is being made now is made in every game, or was sent by another: it is not sent on
var _said: Array = []           # seen and heard since the last sending: [kind, where, what..., air]
var beat := 0.0                 # one clock for everything that keeps time in the world, the same in every game (seconds)
var _beat_far := 0.0            # how far this game's beat is from the host's, still to be made up
var t_beat := 0.0
var marks := {}                 # what has been set off and when, by the beat (a puffball): key -> beat
var relay := true               # false while showing something another game told us about, so it is not told back
var last_area := ""
var till := {}                  # the customer at the head of the line in the host's shop, for a joiner standing at the counter
var seat := 0                   # which joiner this game is, as the host counts them: the numbers it gives to what it makes start from here
var my_uid := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	multiplayer.peer_connected.connect(_peer_in); multiplayer.peer_disconnected.connect(_peer_out)
	multiplayer.connected_to_server.connect(_got_in)
	multiplayer.connection_failed.connect(_next_try)
	multiplayer.server_disconnected.connect(_line_lost)
	var sm := multiplayer as SceneMultiplayer
	sm.auth_callback = _auth; sm.auth_timeout = 12.0; sm.peer_authenticating.connect(_ask_who); sm.peer_authentication_failed.connect(_not_let_in)
	meet = NetMeet.new(); add_child(meet); meet.word.connect(_word)
	uid = String(G.settings.get("net_uid", "")); my_name = String(G.settings.get("net_name", "Hero"))
	if uid == "": uid = "%08x%08x" % [randi(), randi()]; G.settings["net_uid"] = uid; G.save_settings()
	G.toast.connect(func(text: String, icon: String): if air >= WORLD: show("toast", Sfx.src, [text, icon]))
	G.news.connect(func(text: String, icon: String): if air >= WORLD: show("news", Sfx.src, [text, icon]))

# ------------------------------------------------------------------ what is seen and heard (1.9.0)
func air_on(how: int) -> void: _airs.append(air); air = how
func air_off() -> void: air = _airs.pop_back() if not _airs.is_empty() else OFF
func live() -> bool: return on and air != OFF and hushed == 0 and not peers.is_empty()
func show(k: String, at: Vector2, what: Array) -> void:
	## Something was seen or heard here. It goes to the others with the rest of what this frame made (_send_said).
	if not live() or _said.size() >= 240: return
	if at.x == INF:
		var w = world()
		if w == null: return
		at = w.player.position if air != SHOP else w.town.till()
	_said.append([k, at, what, air])

func _send_said() -> void:
	if _said.is_empty(): return
	var list := _said; _said = []; var w = world()
	if w == null: return
	var a := area()
	for id in peers:
		var av: Dictionary = peers[id].av; var pa := String(peers[id].get("area", ""))
		if av.is_empty() or pa == "": continue
		var out := []
		for e in list:
			if String(e[0]) in ["toast", "news", "ending", "grand_end", "relic", "plans", "ranked"]:
				if int(e[3]) == SHOP or pa == a: out.append([e[0], e[1], e[2]])
			elif (a if int(e[3]) != SHOP else _area_of(w, e[1])) == pa and (e[1] as Vector2).distance_to(av.p) < 640.0: out.append([e[0], e[1], e[2]])
		if not out.is_empty(): _count("seen", out); seen_.rpc_id(id, out)

@rpc("any_peer", "reliable", "call_remote", 4)
func seen_(list: Array) -> void:
	var w = world(); var from := multiplayer.get_remote_sender_id()
	if w == null or not peers.has(from): return
	hushed += 1; relay = false; var was := Sfx.src
	for e in list: heard_n[String(e[0])] = int(heard_n.get(String(e[0]), 0)) + 1; NetShow.one(w, String(e[0]), e[1], e[2], from)
	Sfx.src = was; relay = true; hushed -= 1
var heard_n := {}               # how many of each kind of sight and sound the others have sent (for the tests)

@rpc("authority", "unreliable_ordered", "call_remote", 1)
func beat_(t: float) -> void:
	_beat_far = t + 0.03 - beat
	if absf(_beat_far) > 1.0: beat = t + 0.03; _beat_far = 0.0
func mark(key: String) -> void:
	## Something that is set off was set off now: said to everyone, so it goes off for all of them.
	marks[key] = beat
	if on: mark_.rpc(key, beat)
@rpc("any_peer", "reliable")
func mark_(key: String, t: float) -> void: if _known(): marks[key] = t
@rpc("authority", "reliable")
func marks_(all: Dictionary, t: float) -> void: marks = all; beat = t

func main(): return get_tree().root.get_node_or_null("Main")
func world(): var m = main(); return m.world if m != null and is_instance_valid(m.world) and m.world.player != null else null
func client() -> bool: return on and not is_host
func set_name_(n: String) -> void: my_name = n.strip_edges().substr(0, 14) if n.strip_edges() != "" else "Hero"; G.settings["net_name"] = my_name; G.save_settings()

# ------------------------------------------------------------------ hosting and joining
## 1.9.0. A shop has one code of eight letters, for good (or until the host makes a new one). It finds the game (NetMeet), it is what a game must know to be let
## in (_auth), and what everything sent is locked with (NetLink).
func version() -> String: return String(ProjectSettings.get_setting("application/config/version", ""))
func join_code() -> String:
	## This shop's code.
	if String(G.state.get("meet", "")) == "": G.state["meet"] = NetMeet.new_code()
	return String(G.state.meet)
func enet() -> ENetMultiplayerPeer: return link.e if link != null else null
func host_start() -> String:
	## Opens this game to others. Returns "" or what went wrong.
	if on: return ""
	var from := meet.scout_done(); link = NetLink.new(); var err := link.e.create_server(PORT, 7)
	if err != OK: link = null; return "Could not open the game to others (port %d is in use, or blocked)." % PORT
	G.backup_save()                                                    # whatever friends do, this is there to go back to
	multiplayer.multiplayer_peer = link; on = true; is_host = true; me = 1; peers.clear(); owners.clear(); shadow = _shared(G.state)
	if not G.state.has("guests"): G.state["guests"] = {}
	meet.host_open(join_code(), {"n": String(G.state.town_name), "by": my_name, "v": version(), "a": from.get("a", ""), "p": from.get("p", 0), "h": addresses(), "u": ""})
	_assign(); roster.emit(); return ""

# ---- being let in ----
## Each side proves it has the code without saying it: the host sends a number, the friend's game answers with a number of its own and both of them signed with
## the code; the host checks that, and signs them back the other way round, so the friend knows it is the right shop too. Until this is done the engine reads
## nothing else from the other side. Five wrong answers from one address and it is not listened to for ten minutes.
var _nonce := {}                # who is being asked -> the number they were sent
var _wrong := {}                # address -> [how many wrong answers, when the last]
func _addr_of(id: int) -> String: var p := enet().get_peer(id) if enet() != null and link.ids.has(id) else null; return p.get_remote_address() if p != null else ""
func _shut_out(a: String) -> bool: return _wrong.has(a) and int(_wrong[a][0]) >= 5 and Time.get_ticks_msec() - int(_wrong[a][1]) < 600000
func _ask_who(id: int) -> void:
	if not is_host: return
	if _shut_out(_addr_of(id)): link.e.disconnect_peer(id); return
	var n := NetLink.chance(16); _nonce[id] = n; (multiplayer as SceneMultiplayer).send_auth(id, PackedByteArray([1]) + n)
func _auth(id: int, d: PackedByteArray) -> void:
	var sm := multiplayer as SceneMultiplayer
	if d.is_empty() or link == null: return
	if is_host and d[0] == 2 and d.size() == 49 and _nonce.has(id):
		var sec := NetLink.secret(join_code()); var hn: PackedByteArray = _nonce[id]; var jn := d.slice(1, 17); _nonce.erase(id)
		if not NetLink.same(d.slice(17), NetLink.mac_of(sec, "join".to_utf8_buffer() + hn + jn)):
			var a := _addr_of(id); var w: Array = _wrong.get(a, [0, 0]); _wrong[a] = [int(w[0]) + 1, Time.get_ticks_msec()]; link.e.disconnect_peer(id); return
		_wrong.erase(_addr_of(id)); sm.send_auth(id, PackedByteArray([3]) + NetLink.mac_of(sec, "host".to_utf8_buffer() + jn + hn))
		link.lock(id, sec, hn, jn, true); sm.complete_auth(id)
	elif not is_host and id == 1 and d[0] == 1 and d.size() == 17 and _nonce.is_empty():
		var hn2 := d.slice(1); var jn2 := NetLink.chance(16); _nonce = {"h": hn2, "j": jn2}
		sm.send_auth(1, PackedByteArray([2]) + jn2 + NetLink.mac_of(NetLink.secret(String(seek.code)), "join".to_utf8_buffer() + hn2 + jn2))
	elif not is_host and id == 1 and d[0] == 3 and d.size() == 33 and _nonce.has("j"):
		var sec3 := NetLink.secret(String(seek.code))
		if not NetLink.same(d.slice(1), NetLink.mac_of(sec3, "host".to_utf8_buffer() + PackedByteArray(_nonce.j) + PackedByteArray(_nonce.h))): _give_up("That code is for a different game."); return
		link.lock(1, sec3, _nonce.h, _nonce.j, false); sm.complete_auth(1)
func _not_let_in(_id: int) -> void:
	if on and not is_host: _next_try()
func _got_in() -> void:
	me = multiplayer.get_unique_id(); _patient(1); hello.rpc_id(1, uid, my_name, version())

# ---- finding a friend's game ----
## seek: {"code", "step": "word" waiting for word of it, "knock" both sides knocking, "try" connecting, "t" how long, "tries": [[address, port, our port, seconds]], "helped"}
var seek := {}
func games() -> Array: return G.settings.get("net_games", [])      # the shops this player has joined before: {"code", "n", "by"}
func join_by(text: String) -> String:
	## Joins by whatever the friend was given: the code, or the code and an address ("ABCD-EFGH 84.12.3.4"). Returns "" or what is wrong with it.
	var bits := text.strip_edges().replace(",", " ").replace("@", " ").split(" ", false); var addr := ""; var code := ""
	for b in bits:
		var a := b.get_slice(":", 0)
		if a.is_valid_ip_address() or (a.contains(".") and a.length() > 3): addr = b
		else: code += b
	code = NetMeet.tidy(code)
	if code == "": return "A code has eight letters and numbers, like ABCD-EFGH. Ask the host for it."
	return find(code, addr)
func find(code: String, addr := "") -> String:
	if on: leave()
	stop_looking(); seek = {"code": code, "step": "word", "t": 0.0, "tries": [], "helped": false, "from": randi_range(28000, 58000), "n": ""}
	if addr != "": seek.tries = [[addr.get_slice(":", 0), int(addr.get_slice(":", 1)) if addr.contains(":") else PORT, 0, 8.0]]; seek.step = "try"; seek["direct"] = true; _try_now(); return ""
	meet.scout(int(seek.from)); meet.listen_to(code)
	if meet._ear == null: meet.look_round(true)
	finding.emit("Looking for the game..."); return ""
func looking() -> bool: return not seek.is_empty() and not (on and not peers.is_empty())
func stop_looking() -> void:
	if not is_host: meet.close()
	seek = {}; _nonce = {}
func _word(d: Dictionary) -> void:
	## Word from the host, left under the code.
	if seek.is_empty() or is_host: return
	if String(d.get("k", "")) == "shut" and seek.step == "word": seek.erase("word"); return
	if String(d.get("k", "")) == "open": seek["word"] = d; seek.n = String(d.get("n", ""))
func _seek_tick(dt: float) -> void:
	if seek.is_empty() or is_host: return
	seek.t = float(seek.t) + dt
	match String(seek.step):
		"word":
			for ip in meet.near:                                        # on this very network: no need to go out and back in
				if String(meet.near[ip].topic) == NetMeet.topic(String(seek.code)): seek.n = String(meet.near[ip].n); seek["word"] = {"n": meet.near[ip].n, "v": meet.near[ip].v}; seek.tries = [[ip, int(meet.near[ip].p), 0, 6.0]]; seek.step = "try"; _try_now(); return
			if seek.has("word") and meet.scouted() and float(seek.t) > 0.5:
				if String(seek.word.get("v", "")) != version(): _give_up("%s is playing version %s. You have %s. You both need the same version." % [String(seek.word.get("by", "The host")), String(seek.word.get("v", "?")), version()]); return
				var me_at := meet.scout_done(); meet.knock(me_at); seek.step = "knock"; seek.t = 0.0; finding.emit("Found %s. Connecting..." % seek.n)
			elif float(seek.t) > 5.0: finding.emit("That game isn't open yet. You'll join as soon as it is." if meet.read_ok else "Can't reach the internet. Looking on your own network...")
		"knock":
			if float(seek.t) > 1.2:                                       # time for the host's game to have read it, and begun to knock from its side
				var w: Dictionary = seek.word; var out_: Array = [[String(w.get("a", "")), int(w.get("p", 0)), int(seek.from), 7.0]] if String(w.get("a", "")) != "" else []
				var home: Array = (w.get("h", []) as Array).map(func(a): return [String(a), PORT, 0, 2.0])
				seek.tries = home + out_ if String(w.get("a", "?")) == String(meet.seen.get("a", "!")) else out_ + home
				if String(w.get("u", "")) != "": seek.tries.append([String(w.u), PORT, 0, 5.0])
				seek.step = "try"; _try_now()
		"help":
			if String(seek.word.get("u", "")) != "": seek.tries = [[String(seek.word.u), PORT, 0, 7.0]]; seek.step = "try"; _try_now()
			elif float(seek.t) > 16.0: _give_up("Found %s, but couldn't connect. Try again, or join the same network." % seek.n)
		"try":
			if on and link != null and peers.is_empty() and link.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTING:
				_try_t += dt
				if _try_t > _try_long: _next_try()
var _try_t := 0.0; var _try_long := 6.0
func _try_now() -> void:
	if (seek.tries as Array).is_empty(): _next_try(); return
	var q: Array = seek.tries.pop_front(); _drop_line(); link = NetLink.new(); _nonce = {}; _try_t = 0.0; _try_long = float(q[3])
	if link.e.create_client(String(q[0]), int(q[1]), 0, 0, 0, int(q[2])) != OK: link = null; _next_try.call_deferred(); return
	multiplayer.multiplayer_peer = link; on = true; is_host = false
func _next_try() -> void:
	## A way in did not answer: the next one, or ask the host's router for help, or give up.
	if seek.is_empty(): return
	if not (seek.tries as Array).is_empty(): _try_now(); return
	_drop_line()
	if seek.has("word") and not seek.helped and not seek.get("direct", false): seek.helped = true; seek.step = "help"; seek.t = 0.0; meet.knock({"a": meet.seen.get("a", ""), "p": meet.seen.get("p", 0), "help": 1}); finding.emit("Asking %s to let you in..." % seek.n); return
	_give_up("Couldn't reach that game. Check the code, and that your friend is hosting.")
func _give_up(why: String) -> void: _drop_line(); stop_looking(); failed.emit(why)
func _drop_line() -> void:
	if on and not is_host: _reset()

# ---- the router: only asked to open when a friend can get in no other way, and for an hour at a time ----
func _open_way() -> void:
	if way == "asking" or way == "open": return
	way = "asking"; public = ""
	if _upnp_thread != null and _upnp_thread.is_started(): _upnp_thread.wait_to_finish()
	_upnp_thread = Thread.new(); _upnp_thread.start(_ask_router)
func _ask_router() -> void:
	var u := UPNP.new(); var ok := false; var addr := ""
	if u.discover(2500, 2, "InternetGatewayDevice") == UPNP.UPNP_RESULT_SUCCESS and u.get_gateway() != null and u.get_gateway().is_valid_gateway():
		ok = u.add_port_mapping(PORT, PORT, "TCG Hero", "UDP", 3600) == UPNP.UPNP_RESULT_SUCCESS
		if ok: addr = u.query_external_address()
	_router_said.call_deferred(u, ok, addr)
func _router_said(u: UPNP, ok: bool, addr: String) -> void:
	_upnp = u if ok else null; public = addr if ok else ""; way = "open" if ok and addr != "" else "shut"
	if on and is_host: meet.host_word({"u": public}); roster.emit()
func _close_way() -> void:
	if _upnp != null: _upnp.delete_port_mapping(PORT, "UDP"); _upnp = null
	if way != "asking": way = ""; public = ""

# ---- who may stay ----
func remove(id: int) -> void:
	## The host sends someone away. They cannot come back until they are let back.
	if not is_host or not peers.has(id): return
	var u := String(peers[id].uid); var nm := String(peers[id].name)
	if u != "": var out_: Dictionary = G.state.get("out", {}); out_[u] = nm; G.state["out"] = out_
	refuse.rpc_id(id, "%s has removed you from the game." % my_name); get_tree().create_timer(0.4, true, false, true).timeout.connect(func(): if link != null and link.ids.has(id): link.e.disconnect_peer(id))
func let_back(u: String) -> void: (G.state.get("out", {}) as Dictionary).erase(u)
func fresh_code() -> void:
	## A new code for this shop: whoever has only the old one can no longer find it or get in. Those who are here stay.
	G.state["meet"] = NetMeet.new_code()
	if on and is_host: var c := meet.card.duplicate(); meet.close(); meet.host_open(join_code(), c)
	roster.emit()

func _exit_tree() -> void:
	_close_way()
	if _upnp_thread != null and _upnp_thread.is_started(): _upnp_thread.wait_to_finish()

@rpc("authority", "reliable")
func bye_() -> void: _said_bye = true
var _said_bye := false
func leave() -> void:
	if is_host:
		_close_way(); meet.close()
		if not peers.is_empty(): bye_.rpc(); if enet().host != null: enet().host.flush()
	if client() and world() != null: world().store_player(); record_.rpc_id(1, uid, G.state.player); if enet().host != null: enet().host.flush()
	if link != null: link.close()
	_reset(); stop_looking()
func _line_lost() -> void:
	## The host's game is no longer there: closed, or the line between you went.
	var was: String = String(seek.get("code", "")); var here_: bool = not G.state.is_empty() and world() != null
	if here_: world().store_player(); kept = {"rec": (G.state.player as Dictionary).duplicate(true), "at": Time.get_ticks_msec(), "code": was}
	var over := _said_bye; _reset(); closed.emit("The host closed the game." if over or was == "" or not here_ else "")
var kept := {}                  # this hero as they were when the line dropped, for when it is back

var _up := 0
func _reset() -> void:
	_up = 0
	for id in peers:
		if is_instance_valid(peers[id].get("node")): peers[id].node.queue_free()
	for k in mirror:
		if is_instance_valid(mirror[k]): mirror[k].queue_free()
	if link != null: link.close(); link = null
	peers.clear(); owners.clear(); cre.clear(); pik.clear(); mirror.clear(); till = {}; _said.clear(); marks.clear(); inst_n.clear(); _nonce = {}; _said_bye = false; on = false; is_host = false; me = 1; multiplayer.multiplayer_peer = null; roster.emit()

func addresses() -> Array:
	## This computer's addresses on its own network, the likeliest first.
	var out := []
	for a in IP.get_local_addresses():
		if a.count(".") == 3 and not a.begins_with("127.") and not a.begins_with("169.254."): out.append(a)
	out.sort_custom(func(x, y): return int(String(x).begins_with("192.168.")) > int(String(y).begins_with("192.168."))); return out.slice(0, 4)

func names() -> Array:
	var out := [my_name + " (you)"]
	for id in peers: out.append(String(peers[id].get("name", "Hero")))
	return out

func _patient(id: int, secs := 120) -> void:
	## 0.92.0: building the world on joining (or on a slow computer, a zone) can hold a game up for several seconds. The network's own default
	## gives up on a player after about five seconds without an answer, and the joiner was dropped while their world was still being laid out.
	## Now a player is let go only after 30 seconds without an answer.
	## 1.9.0: two minutes until their world is up and they have been heard from: a slow computer can take longer than 30 seconds over it.
	var ep := enet(); var pp := ep.get_peer(id) if ep != null and link.ids.has(id) else null
	if pp != null: pp.set_timeout(32, secs * 1000, secs * 1000 + 30000)

func _known() -> bool:
	## Whether whoever sent the message now being read is one of the players here. (Nothing from anyone else gets this far; this is a second lock on the same door.)
	var from := multiplayer.get_remote_sender_id(); return from == 0 or peers.has(from)      # 0: not a message at all, but this game itself
static func art_ok(p: String) -> bool:
	## Whether a picture another game names is one of this game's own.
	return p.begins_with("res://assets/actors/") and p.ends_with(".png") and not p.contains("..") and ResourceLoader.exists(p)

func _peer_in(id: int) -> void:
	if is_host: _patient(id)
	if not is_host and id != 1 and not peers.has(id): peers[id] = {"name": "Hero", "uid": "", "av": {}, "node": null, "area": ""}

func _peer_out(id: int) -> void:
	if not peers.has(id): return
	var nm := String(peers[id].get("name", "Hero"))
	if is_instance_valid(peers[id].get("node")): peers[id].node.queue_free()
	peers.erase(id); roster.emit(); G.toast.emit("%s left the game." % nm, "house")
	if is_host: _assign()

@rpc("any_peer", "reliable")
func hello(uid_: String, name_: String, ver: String) -> void:
	if not is_host: return
	var id := multiplayer.get_remote_sender_id()
	if ver != version(): refuse.rpc_id(id, "The host is playing version %s. You have %s." % [version(), ver.substr(0, 12)]); return
	if uid_.length() < 6 or uid_.length() > 40: return
	if (G.state.get("out", {}) as Dictionary).has(uid_): refuse.rpc_id(id, "The host has removed you from this game."); return
	name_ = name_.strip_edges().substr(0, 14) if name_.strip_edges() != "" else "Hero"
	for old in peers.keys():                                          # the same player, back before their old line was given up: that one goes
		if String(peers[old].uid) == uid_ and old != id: link.e.disconnect_peer(old); _peer_out(old)
	peers[id] = {"name": name_.substr(0, 14), "uid": uid_, "av": {}, "node": null, "area": ""}
	var rec = (G.state.get("guests", {}) as Dictionary).get(uid_)
	var seats: Array = G.state.get("seats", [])
	if not seats.has(uid_): seats.append(uid_); G.state["seats"] = seats
	var wd = world()
	if wd != null and wd.dig != null: wd.dig.keep()                    # (all that has been dug so far)
	welcome.rpc_id(id, _shared(G.state), rec if rec != null else {}, owners, _roster(), seats.find(uid_) + 1)
	for k in marks.keys(): if beat - float(marks[k]) > 60.0: marks.erase(k)
	marks_.rpc_id(id, marks, beat)
	roster_.rpc(_roster()); roster.emit(); G.toast.emit("%s joined the game." % name_.substr(0, 14), "house")

@rpc("authority", "reliable")
func refuse(why: String) -> void:
	if world() != null: _said_bye = true; _reset(); stop_looking(); closed.emit(why)
	else: _give_up(why)

@rpc("authority", "reliable")
func welcome(shared: Dictionary, rec: Dictionary, owners_: Dictionary, roster__: Dictionary, seat_: int) -> void:
	G.slot = -1; G.state = _copy(shared); shadow = _copy(shared); owners = owners_; _take_roster(roster__)
	seat = seat_; my_uid = _top_uid(G.state, seat * 10000000) - seat * 10000000
	G.state["player"] = rec if not rec.is_empty() else G.fresh_player()
	G.state.player["x"] = 0.0; G.state.player["y"] = float((DB.OVER + 10) * DB.TILE)      # you come in at the shop's door
	if not kept.is_empty() and String(kept.code) == String(seek.get("code", "")) and Time.get_ticks_msec() - int(kept.at) < 180000: rec = kept.rec; G.state["player"] = rec; record_.rpc_id(1, uid, rec)      # back after the line dropped: as they were at that moment
	kept = {}; G.offline_report = {}; G.recalc()
	var known: Array = games().filter(func(q): return String(q.code) != String(seek.get("code", ""))); known.push_front({"code": String(seek.get("code", "")), "n": String(G.state.town_name), "by": String(roster__.get(1, "Host"))}); G.settings["net_games"] = known.slice(0, 5); G.save_settings()
	meet.close(); meet.look_round(false); welcomed.emit(rec.is_empty())

func _top_uid(v, base: int) -> int:
	## The highest number already given out in a joiner's own range, so they carry on from it.
	var top := base
	if v is Dictionary:
		if v.has("uid") and int(v.uid) > base and int(v.uid) < base + 10000000: top = int(v.uid)
		for k in v: top = maxi(top, _top_uid(v[k], base))
	elif v is Array:
		for e in v: top = maxi(top, _top_uid(e, base))
	return top

func _roster() -> Dictionary:
	var out := {1: my_name}
	for id in peers: out[id] = peers[id].name
	return out

@rpc("authority", "reliable")
func roster_(r: Dictionary) -> void: _take_roster(r); roster.emit()

func _take_roster(r: Dictionary) -> void:
	for id in r:
		if int(id) == me: continue
		if not peers.has(int(id)): peers[int(id)] = {"name": String(r[id]), "uid": "", "av": {}, "node": null, "area": ""}
		else: peers[int(id)].name = String(r[id])

func record_now() -> void:
	## 0.79.0: a joiner who has just moved gold or things between themselves and the shop tells the host their own record at once,
	## not at the next six-second turn: if the line drops in between, nothing is kept twice.
	if not client(): return
	var w = world()
	if w == null: return
	w.store_player(); record_.rpc_id(1, uid, G.state.player); t_rec = 6.0
@rpc("any_peer", "reliable")
func record_(uid_: String, rec: Dictionary) -> void:
	## A joiner's own hero, kept in the host's save: their own, and no one else's.
	var from := multiplayer.get_remote_sender_id()
	if is_host and peers.has(from) and String(peers[from].uid) == uid_ and uid_ != "": G.state["guests"][uid_] = rec

# ------------------------------------------------------------------ the shared state
const DIG_OWN := ["bits", "fill", "at"]
static func _melt(have, more) -> void:
	## Two games each began to write down the same layer at the same moment: both stay.
	if have is Dictionary and more is Dictionary:
		for k in more:
			if k in DIG_OWN: continue
			if not (have as Dictionary).has(k): have[k] = more[k].duplicate(true) if more[k] is Dictionary or more[k] is Array else more[k]
			elif have[k] is Dictionary or have[k] is Array: _melt(have[k], more[k])
			else: have[k] = more[k]
	elif have is Array and more is Array:
		var known_ := (have as Array).map(func(e): return JSON.stringify(e))
		for e in more: if not known_.has(JSON.stringify(e)): have.append(e.duplicate(true) if e is Dictionary or e is Array else e)
func _copy(v):
	return v.duplicate(true) if (v is Dictionary or v is Array) else v

func _shared(st: Dictionary) -> Dictionary:
	var out := {}
	for k in st:
		if not SKIP.has(k): out[k] = _copy(st[k])
	return out

func _keyed(a) -> bool: return a is Array and not a.is_empty() and a[0] is Dictionary and a[0].has("uid")

func _diff(a, b, path: Array, out: Array, counting: bool) -> void:
	## What turns a into b, as a list of [path, kind, value].
	if a is Dictionary and b is Dictionary:
		var rock: bool = path.size() in [1, 3] and String(path[0]) == "dig"      # what has been dug out goes a way of its own (Dig.say)
		for k in b:
			if rock and k in DIG_OWN: continue
			if not a.has(k): out.append([path + [k], "set", _copy(b[k])])
			else: _diff(a[k], b[k], path + [k], out, counting or (path.is_empty() and COUNT.has(k)) or String(k) == "loaded" or (path.size() > 1 and String(path[0]) == "dig" and String(k) in ["hold", "coal", "lodes"]))      # 1.15.0: what is loaded in a machine is added up, like the stock
		for k in a:
			if not b.has(k) and not (rock and k in DIG_OWN): out.append([path + [k], "del", null])
	elif a is Array and b is Array:
		if (_keyed(a) or _keyed(b)) and (a.is_empty() or _keyed(a)) and (b.is_empty() or _keyed(b)):      # things with a number of their own: added, taken away or changed one by one
			var ia := {}; var ib := {}
			for e in a: ia[int(e.uid)] = e
			for e in b: ib[int(e.uid)] = e
			for u in ib:
				if not ia.has(u): out.append([path, "ins", _copy(ib[u])])
				else: _diff(ia[u], ib[u], path + ["#%d" % u], out, counting)
			for u in ia:
				if not ib.has(u): out.append([path, "rem", u])
		elif a.size() == b.size():
			for i in a.size(): _diff(a[i], b[i], path + [i], out, counting)
		else:                                                          # a plain list that grew or shrank: say what left it and what joined it
			var left := []; var sb := []
			for e in b: sb.append(JSON.stringify(e))
			for e in a:
				var i := sb.find(JSON.stringify(e))
				if i >= 0: sb[i] = null
				else: left.append(e)
			for e in left: out.append([path, "ldel", _copy(e)])
			for i in sb.size():
				if sb[i] != null: out.append([path, "ladd", _copy(b[i])])
	elif (a is int or a is float) and (b is int or b is float):
		if not is_equal_approx(float(a), float(b)): out.append([path, "add", b - a] if counting else [path, "set", b])
	elif typeof(a) != typeof(b) or a != b: out.append([path, "set", _copy(b)])

func _step(cur, key):
	if cur is Dictionary: return cur.get(key)
	if cur is Array:
		if key is String and String(key).begins_with("#"):
			var u := int(String(key).substr(1))
			for e in cur:
				if e is Dictionary and int(e.get("uid", -1)) == u: return e
			return null
		return cur[int(key)] if int(key) >= 0 and int(key) < cur.size() else null
	return null

func _apply(root: Dictionary, op: Array) -> void:
	var path: Array = op[0]; var kind: String = op[1]; var val = op[2]; var cur = root
	var whole: bool = kind in ["ins", "rem", "ladd", "ldel"]
	for i in (path.size() if whole else path.size() - 1):
		cur = _step(cur, path[i])
		if cur == null: return
	var key = null if whole else path[-1]
	if cur is Array and not whole:
		if key is String and String(key).begins_with("#"):
			var u := int(String(key).substr(1)); key = -1
			for i in cur.size():
				if cur[i] is Dictionary and int(cur[i].get("uid", -1)) == u: key = i
		if int(key) < 0 or int(key) >= cur.size(): return
	match kind:
		"set": cur[key] = _copy(val)
		"del":
			if cur is Dictionary: cur.erase(key)
		"add": cur[key] = (cur.get(key, 0) if cur is Dictionary else cur[key]) + val
		"ins":
			if cur is Array and not cur.any(func(e): return e is Dictionary and int(e.get("uid", -1)) == int(val.uid)): cur.append(_copy(val))
		"rem":
			if cur is Array:
				for i in cur.size():
					if cur[i] is Dictionary and int(cur[i].get("uid", -1)) == int(val): cur.remove_at(i); break
		"ladd":
			if cur is Array: cur.append(_copy(val))
		"ldel":
			if cur is Array:
				var s := JSON.stringify(val)
				for i in cur.size():
					if JSON.stringify(cur[i]) == s: cur.remove_at(i); break

func changes() -> Array:
	## What has changed in the shared state since it was last sent.
	var ops := []
	for k in G.state:
		if SKIP.has(k): continue
		if not shadow.has(k): ops.append([[k], "set", _copy(G.state[k])])
		else: _diff(shadow[k], G.state[k], [k], ops, COUNT.has(k))
	for k in shadow:
		if not G.state.has(k): ops.append([[k], "del", null])
	return ops

var link_bytes := 0             # and all told, sealed, since the game started
var sent := {}                     # bytes sent, by kind, while NET_STATS is set in the environment (a check on how much playing together sends)
func _count(kind: String, args: Array) -> void:
	if OS.get_environment("NET_STATS") != "": sent[kind] = int(sent.get(kind, 0)) + var_to_bytes(args).size()
func _send_ops() -> void:
	var ops := changes()
	if ops.is_empty(): return
	_count("ops", ops)
	for op in ops: _apply(shadow, op)
	if is_host: ops_.rpc(ops)
	else: ops_.rpc_id(1, ops)

@rpc("any_peer", "reliable")
func ops_(ops: Array) -> void:
	var from := multiplayer.get_remote_sender_id()
	if not _known() or (not is_host and from != 1): return
	ops = ops.filter(func(op): return op is Array and op.size() == 3 and op[0] is Array and not op[0].is_empty() and op[0].size() < 24 and not SKIP.has(String(op[0][0])))      # 1.9.0: nobody can touch another player's hero, the code, or who is let in
	if is_host:
		for id in peers:
			if id != from: ops_.rpc_id(id, ops)
	var w0 = world()
	if w0 != null and w0.dig != null and w0.dig.away:                  # in the lift: what is said about the dig waits until it has arrived
		var held: Array = ops.filter(func(op): return String(op[0][0]) == "dig")
		if not held.is_empty(): w0.dig.late.append(["ops", held]); ops = ops.filter(func(op): return String(op[0][0]) != "dig")
	take_late(ops)
func take_late(ops: Array) -> void:
	if ops.is_empty(): return
	for op in ops:
		if String(op[0][0]) == "dig" and String(op[1]) == "set" and op[2] is Dictionary and op[0].size() <= 3:
			var have = G.state
			for k in op[0]: have = _step(have, k) if have != null else null
			if have is Dictionary and not (have as Dictionary).is_empty() and (op[0].size() != 2 or String(op[0][1]) == "layers"): _melt(have, op[2]); _apply(shadow, op); continue
		_apply(G.state, op); _apply(shadow, op)
	_after(ops)

# ------------------------------------------------------------------ digging together (Dig, "digging together")
func dug(l: int, list: Array) -> void:
	var at := PackedInt32Array(); var what := PackedFloat32Array()
	for q in list: at.append(int(q[0])); what.append(float(q[1]))
	dug_n[0] += list.size(); dug_.rpc(l, at, what)
var dug_n := [0, 0]             # tiles told to the others, and heard of from them (for the tests)
@rpc("any_peer", "reliable")
func dug_(l: int, at: PackedInt32Array, what: PackedFloat32Array) -> void:
	if not _known() or at.size() != what.size() or at.size() > 4000 or l < 0 or l > DigThemes.LAST or not G.state.has("dig"): return
	var w = world(); dug_n[1] += at.size()
	if w == null or w.dig == null: Dig.put_away(l, at, what)
	else: w.dig.dug_by(l, at, what)

func _after(ops: Array) -> void:
	## The shop here is made to match what another player changed.
	var tops := {}
	for op in ops: tops[String(op[0][0])] = true
	if tops.has("buildings") or tops.has("studies") or tops.has("relics") or tops.has("hall_level") or tops.has("crew"): G.recalc()
	var w = world()
	if w != null:
		if tops.has("hall_level"): w.rebuild_shop()
		if tops.has("buildings") or tops.has("hall_level"): w.town.net_sync()
		if tops.has("finish") or tops.has("facade"): w.town.net_look()      # 0.93.0: room finishes and the shop's paint
		if tops.has("cut"): w.net_cut()
		if tops.has("poi"): w.poi_refresh()
		if w.dig != null and (tops.has("dig") or tops.has("poi")): w.dig.synced(ops.filter(func(op): return String(op[0][0]) == "dig")); w.dig.unlocked(ops.filter(func(op): return String(op[0][0]) == "poi" and op[0].size() > 1).map(func(op): return String(op[0][1])))
	if tops.has("journal"): G.journal_changed.emit()
	tops.erase("time"); tops.erase("play_time")                       # the host's clock ticks many times a second: that alone is no reason to lay every open window out again
	if not tops.is_empty(): G.changed.emit()

@rpc("any_peer", "reliable")
func flag_(key: String) -> void:
	if not _known(): return
	## A joiner did something the journal was waiting for: the host's journal is the one that turns the page.
	if is_host: G.flag(key)

# ------------------------------------------------------------------ where everyone is
var stood := ""                 # the zone this player was last in, above ground
func area() -> String:
	var w = world()
	if w == null: return ""
	if not w.zone.is_empty():
		stood = ""
		if String(w.zone.get("kind", "")) == "dig": return "" if w.dig.away else "d%d" % Dig.lv      # each layer of the dig is a place of its own; in the lift you are nowhere
		return "z%d" % int(w.zone.get("slot", -1))
	var at: Vector2 = w.player.position; var a := String(w.isle_at(at))
	if a != stood and stood != "" and (String(w.isle_at(at + Vector2(0, 40))) == stood or String(w.isle_at(at - Vector2(0, 40))) == stood): return stood      # 1.21.0: along the line between two zones, who runs what does not change at every step: it takes a few steps past it
	stood = a; return a

func mine() -> bool:
	## Whether this game runs the creatures of the place its player is in.
	return not on or int(owners.get(area(), 0)) == me

func here() -> Array:
	## The peers in the same place as this game's player.
	var out := []; var a := area()
	for id in peers:
		if String(peers[id].get("area", "")) == a and a != "": out.append(id)
	return out

func _assign() -> void:
	## The host says who runs each place: whoever is already running it, for as long as they stay; then anyone else who is there.
	var present := {}; var a := area()
	if a != "": present[a] = [1]
	for id in peers:
		var pa := String(peers[id].get("area", ""))
		if pa != "": present[pa] = (present.get(pa, []) as Array) + [id]
	var changed := false
	for k in owners.keys():
		if not present.has(k): owners.erase(k); changed = true
		elif not (present[k] as Array).has(int(owners[k])): owners[k] = (present[k] as Array).min(); changed = true
	for k in present:
		if not owners.has(k): owners[k] = (present[k] as Array)[0]; changed = true
	if changed: owners_.rpc(owners); _owning()

@rpc("authority", "reliable")
func owners_(o: Dictionary) -> void: owners = o; _owning()

var ran := ""                   # 1.21.0: the place this game runs now, once it has taken it over
func _owning() -> void:
	## If the place this player is in has just become theirs to run, what was only shown here comes to life where it stands.
	var w = world()
	if w == null or not mine(): ran = ""; return
	if ran == area(): return
	ran = area(); w.took_over()
	for c in w.creatures:
		if is_instance_valid(c) and c.puppet:
			c.puppet = false; c.home = c.position; c.kv = c.net_kv; c.quarry = null
			if c.is_boss and BossBook.by_tag(String(c.inst.get("tag", ""))) != "": var at_: Vector2 = c.ghost.home if c.ghost != null else c.position; c.no_ghost(); c.extra.clear(); w.give_fight(c, at_)      # 1.7.0: its fight starts over, in this game
	_adopt()
func _drop(c) -> void:
	var w = world(); w.creatures.erase(c)
	if c.fight != null: c.fight.over = true; c.fight.queue.clear(); c.fight.unshow()
	if w.boss == c: w.boss = null
	c.queue_free()
func _left(was: String) -> void:
	## 1.21.0: this player has walked out of a place. What another game ran there was only shown here, and goes. What this game ran there goes on in the game
	## of whoever is still there. (It all used to stay here as well, as a second copy: with a few of you walking from zone to zone, the enemies along the
	## borders doubled and doubled again, and some of them stood frozen.) If nobody is left there, what was after you is still after you.
	var w = world(); ran = ""
	if w == null: return
	var others := anyone_in(was)
	for c in w.creatures.duplicate():
		if is_instance_valid(c) and c.state != Creature.S_DEAD and (c.puppet or (others and not c.spar)): _drop(c)
func _tidy() -> void:
	## 1.21.0: every creature is run by one game, the one that runs the place. What followed this player into a place that is someone else's to run is handed over.
	var w = world(); var o := int(owners.get(area(), 0))
	if w == null: return
	for c in w.creatures.duplicate():
		if not is_instance_valid(c) or c.state == Creature.S_DEAD: continue
		if c.puppet:
			if cre.get(c.net_id) != c: _drop(c)
		elif o != 0 and o != me and not c.spar:
			if c.aggro and not c.is_boss and w.zone.is_empty(): over_.rpc_id(o, c.inst, c.position, c.hp / maxf(1.0, c.max_hp))
			_drop(c)
	_owning()
@rpc("any_peer", "reliable")
func over_(inst: Dictionary, pos: Vector2, share: float) -> void:
	## An enemy that chased a player over the line between two zones: it goes on here.
	if not _known(): return
	var w = world()
	if w == null or not mine() or not w.zone.is_empty() or not pos.is_finite() or not is_finite(share) or inst.get("boss", false) or not DB.species.has(String(inst.get("sp", ""))) or w.creatures.size() > 45: return
	var c = w.spawn_creature(inst.duplicate(true), pos); c.hp = c.max_hp * clampf(share, 0.01, 1.0); c.aggro = true; c.show_bar = 3.0
func _adopt() -> void:
	## Drops whose holder has gone are held by whoever runs the place now.
	if not on or not mine(): return
	var there := here()
	for p in get_tree().get_nodes_in_group("net_pick"):
		if p.puppet and not there.has(p.net_from): p.puppet = false; p.asked = false; p.visible = true

func _avatar() -> Dictionary:
	var w = world(); var p = w.player
	return {"a": area(), "p": p.position, "v": p.vel + p.knock if p.state != Player.DASH else p.dash_dir * Player.DASH_SPEED * float(G.settings.dash), "st": p.state, "tl": p.tool, "f": p.body.frame, "fl": p.body.flip_h, "lk": p.look, "w": p.worn_now.slice(0, 4), "ar": [p.worn_spr.armm.visible, p.worn_spr.armo.visible], "hp": p.hp, "mh": G.max_hp(), "d": p.dead, "lv": int(G.state.player.level),
		"wt": String(p.weapon.texture.resource_path) if p.weapon.texture != null else "", "wm": p.weapon.self_modulate, "wo": p.weapon.offset, "wo2": p.weapon2.offset, "h": [p.hand.position, p.hand.rotation, p.weapon.flip_v, p.lz[0], p.hand.visible, p.pose_row],
		"h2": [p.hand2.position, p.hand2.rotation, p.weapon2.flip_v, p.lz[1], p.hand2.visible, p.pose_row2], "sh": [p.shield.position, p.shield.visible, p.lz[2], p.shield_fr, 1 if p.shield.texture == DB.t("actors/w_shield_back_g") else (2 if p.shield.texture == DB.t("actors/w_shield_turn_g") else 0), p.shield.flip_h], "arm": p.arm_data, "sl": p.sleeve_col, "gl": p.glove_col, "bp": p.body.position, "bs": p.body.scale,
		"mt": [p.rig.position, snappedf(p.rig.rotation, 0.01)], "cg": [snappedf(p.charge_shown(), 0.02), p.blade_mid().round(), p.charge_ramp()] if p.charge_shown() > 0.0 else [],
		"fxs": [p.rage_t, p.ward_hp, p.thorn_t, p.aim, p.snare_t, p.ward_flash, p.thorn_flash, p.chill_t, p.burn_t], "do": w.hud.doing(), "kn": p.kn.look(), "ws": w.town.hand_uid() if w.town != null else -1, "ln": G.lantern(), "rd": int(w.dig.rails.ride.m.uid) if w.dig != null and w.dig.on() and w.dig.rails != null and w.dig.rails.ride != null else 0, "gh": w.dig.danger.seen_ghosts() if w.dig != null and w.dig.on() and w.dig.danger != null else PackedVector2Array()}      # 0.88.0: ws: the station they are working by hand, which runs in everyone's game

const AV_LOOK := ["lk", "w", "sl", "gl", "wt", "wm"]      # 0.92.0: how a player looks changes seldom and is big: it goes reliably, apart from the 15-a-second update
var t_avl := 0.0; var avl_sent := 0; var t_far := 0.0

@rpc("any_peer", "unreliable_ordered", "call_remote", 1)
func av_(d: Dictionary) -> void:
	if not _known(): return
	var id := multiplayer.get_remote_sender_id()
	if not peers.has(id): return
	var m := d.duplicate(); m.merge(peers[id].get("look", {}), true)      # 0.92.0: the moving part, with their look laid over it
	peers[id].av = m; peers[id].area = String(d.get("a", ""))
	if is_host and not peers[id].has("up"): peers[id]["up"] = Time.get_ticks_msec()      # 1.17.0: the short watch on their line starts twenty seconds after they are first heard from (_process). Started at once, whoever had taken over a minute to load was dropped as they walked in: what they had not answered for that minute counted against them

@rpc("any_peer", "reliable", "call_remote")
func avl_(d: Dictionary) -> void:
	if not _known(): return
	## 0.92.0: their look (face, hair, clothes, what they hold): sent when it changes and every two seconds, so it always arrives whole.
	## (Sent with the moving part it came to more than one network packet, 15 times a second, and on a busy or poor line it could be lost
	## every time: then the other player never appeared.)
	var id := multiplayer.get_remote_sender_id()
	if not peers.has(id): return
	d["lk"] = Looks.fix(d.get("lk", {})); d["wt"] = String(d.get("wt", "")) if art_ok(String(d.get("wt", ""))) else ""; peers[id]["look"] = d
	if not (peers[id].av as Dictionary).is_empty(): (peers[id].av as Dictionary).merge(d, true)

func _send_av(dt: float) -> void:
	var full := _avatar(); var core := {}; var look := {}
	for k in full:
		if k in AV_LOOK: look[k] = full[k]
		else: core[k] = full[k]
	t_far -= dt; var far := {"a": core.a, "p": core.p, "d": core.d, "lv": core.lv, "hp": core.hp, "mh": core.mh}
	for id in peers:                                                  # 1.9.0: every move, for those who are with you; where you are, now and then, for the rest
		if String(peers[id].get("area", "")) == String(core.a): _count("av", [core]); av_.rpc_id(id, core)
		elif t_far <= 0.0: av_.rpc_id(id, far)
	if t_far <= 0.0: t_far = 0.25
	t_avl -= dt; var h := hash(look)
	if h != avl_sent or t_avl <= 0.0: avl_sent = h; t_avl = 2.0; _count("avl", [look]); avl_.rpc(look)

func _puppets() -> void:
	## Everyone in the same place as this player is shown; everyone else is not.
	var w = world()
	if w == null: return
	var a := area()
	for id in peers:
		var pr: Dictionary = peers[id]; var n = pr.get("node"); var same: bool = String(pr.get("area", "")) == a and a != "" and not (pr.av as Dictionary).is_empty() and (pr.av as Dictionary).has("lk") and (pr.av as Dictionary).has("arm")      # 0.92.0: and their look has come
		if same and not is_instance_valid(n):
			n = RemotePlayer.new(); n.world = w; n.peer = id; n.label = String(pr.name); n.position = pr.av.p; w.ents.add_child(n); pr["node"] = n
		elif not same and is_instance_valid(n): n.queue_free(); pr["node"] = null
		if same and is_instance_valid(n): n.take(pr.av)

# ------------------------------------------------------------------ creatures, drops and townsfolk
var inst_n := {}                # creature -> how many times it has been sent: what it is goes with the first few, then once in a while
var here_was: Array = []
func _send_ents() -> void:
	## The creatures this game runs here, the drops it holds, and the ambushes' cover. Whoever runs the place sends the creatures; everyone sends what they dropped.
	var w = world(); var to := here()
	if w == null or to.is_empty(): here_was = []; return
	if to != here_was: here_was = to; inst_n.clear()
	var a := area(); var cl := []; var pl := []; var gl := []; var run := mine()
	if run:
		for c in w.creatures:
			if not is_instance_valid(c) or c.puppet or c.state == Creature.S_DEAD: continue
			if c.net_id == "": n_id += 1; c.net_id = "%d_%d" % [me, n_id]; cre[c.net_id] = c
			var e: Array = c.net_pack(); var had: Array = inst_n.get(c.net_id, [0, 0, 0]); var h := hash(e.slice(2)); var n := int(had[0])      # had: [times sent, how it was, sendings since it changed]
			had = [n + 1, h, 0 if h != int(had[1]) else int(had[2]) + 1]; inst_n[c.net_id] = had
			var word: Array = []                                         # nothing about it has changed: its name in the list is enough, but for once in a while
			if int(had[2]) < 3 or int(had[2]) % 8 == 0: word = e if n < 6 or n % 40 == 0 else [e[0], null] + e.slice(2)
			cl.append([String(e[0]), c.position, word, var_to_bytes(word).size(), c.is_boss])
		for lp in w.lurk_patches: gl.append([lp.at, lp.of])
	for p in get_tree().get_nodes_in_group("net_pick"):
		if p.puppet or p.is_queued_for_deletion(): continue
		if p.net_id == "": n_id += 1; p.net_id = "%d_%d" % [me, n_id]; pik[p.net_id] = p
		pl.append([p.net_id, p.item, p.inst, p.position])
	if not run and pl.is_empty() and not had_pl: return
	had_pl = not pl.is_empty(); var pids := PackedStringArray(pl.map(func(e): return String(e[0])))
	for id in to:
		var from_: Vector2 = peers[id].av.p; var near: Array = cl.filter(func(q): return bool(q[4]) or (q[1] as Vector2).distance_to(from_) < SEEN)      # 1.9.0: each is told of what is round them, not of the far end of the zone
		var ids := PackedStringArray(near.map(func(q): return String(q[0])))
		var bits: Array = near.filter(func(q): return not (q[2] as Array).is_empty()).map(func(q): return [0, q[2], q[3]]) + pl.map(func(e): return [1, e, 90])
		for part in _parts(bits, 1000 - ids.size() * 12 - pids.size() * 12):
			var c1: Array = part.filter(func(e): return e[0] == 0).map(func(e): return e[1]); var p1: Array = part.filter(func(e): return e[0] == 1).map(func(e): return e[1])
			_count("ents", [a, run, ids, pids, c1, p1, gl]); ents_.rpc_id(id, a, run, ids, pids, c1, p1, gl)
const SEEN := 760.0
var had_pl := false
static func _parts(list: Array, most: int) -> Array:
	## 1.9.0: a long list cut into pieces that each fit in one network packet: one lost packet then loses a moment of a few things, not of everything.
	var out := [[]]; var size := 0; most = maxi(500, most)
	for e in list:
		var n: int = int(e[2]) if e.size() == 3 else var_to_bytes(e).size()
		if size + n > most and not (out[-1] as Array).is_empty(): out.append([]); size = 0
		(out[-1] as Array).append(e); size += n
	return out

func anyone_in(a: String) -> bool:
	## Whether any other player is in a place.
	if not on: return false
	for id in peers:
		if String(peers[id].get("area", "")) == a: return true
	return false

func _area_of(w, pos: Vector2) -> String:
	## Which place a spot belongs to, for the shop and the open ground.
	return ("z%d" % World.SHOP_SLOT) if pos.y >= World.OH * World.T else String(w.isle_at(pos))

func _send_folk() -> void:
	## The shop's customers and staff and the people in the street are in the host's game. Whoever is in the shop or a town is shown
	## them, wherever the host's own tamer happens to be.
	var w = world()
	if w == null or not is_host or peers.is_empty(): return
	var wanted := {}
	for id in peers:
		var pa := String(peers[id].get("area", ""))
		if pa != "": wanted[pa] = (wanted.get(pa, []) as Array) + [id]
	if wanted.is_empty(): return
	var by := {}; var who := {}                                       # who can be spoken to: the people of the square, and the staff
	for i in w.town.walkers.size():
		if not w.town.walkers[i].child: who[w.town.walkers[i].n.get_instance_id()] = ["w", i, String(w.town.walkers[i].name)]
	for i in w.town.folk.size(): who[w.town.folk[i].n.get_instance_id()] = ["f", i, String(w.town.folk[i].h.name)]
	for n in w.ents.get_children():
		if not (n is Sprite2D) or not n.visible or n.texture == null or n.has_meta("net_mirror"): continue
		var tp := "seat:" + String(n.get_meta("sheet")) if n.has_meta("seat_face") else ("bench:" + String(n.get_meta("sheet")) if n.has_meta("bench") else String(n.texture.resource_path))      # 1.6.0: a tournament player sitting at the Play Tables
		if not (tp.contains("/actors/") or tp.begins_with("seat:") or tp.begins_with("bench:")): continue
		var a := _area_of(w, n.position)
		if not wanted.has(a): continue
		var labs := []
		for l in n.get_children():
			if l is Label and l.visible and (l.text != "" or l.has_meta("mark")):
				var bar = l.get_node_or_null("wait")
				labs.append([l.text, l.position, l.size, l.get_theme_font_size("font_size"), l.get_theme_color("font_color"), bar.size.x if bar != null else -1.0, bar.color if bar != null else Color.WHITE, l.get_meta("mark", []), (l.get_node("wants").get_meta("kinds", []) if l.has_node("wants") else [])])      # 0.90.0: and the picture held up over a repair, and what they are buying
				for sub in l.get_children():                              # what is written under or over it: the name of a customer you know
					if sub is Label and sub.visible and sub.text != "": labs.append([sub.text, l.position + sub.position, sub.size, sub.get_theme_font_size("font_size"), sub.get_theme_color("font_color"), -1.0, Color.WHITE])
		var marks := []                                                   # 0.90.0: small marks over a customer (the heart of one the Snack Bar served)
		for m in n.get_children():
			if m is Sprite2D and m.has_meta("mark"): marks.append([String(m.get_meta("mark")), m.position])
		var fid: int = n.get_instance_id(); var fixed := [tp, n.hframes, n.vframes, n.self_modulate, n.offset, n.scale, labs, who.get(fid, []), marks, float(n.get_meta("vary", -1.0))]      # 0.92.0: and the colours a townsperson is dressed in
		var fh := hash(fixed); var was_f: Array = folk_n.get(fid, [0, 0])      # 1.9.0: where they are goes ten times a second; what they look like and what is written over them, when it changes (a few times over, in case one is lost) and every three seconds
		if int(was_f[0]) != fh: was_f = [fh, 0]
		was_f[1] = int(was_f[1]) + 1; folk_n[fid] = was_f
		by[a] = (by.get(a, []) as Array) + [[fid, n.frame, n.position, n.flip_h, fixed if int(was_f[1]) <= 4 or (int(was_f[1]) + fid) % 30 == 0 else null]]
	var shop := "z%d" % World.SHOP_SLOT; var head := {}
	if wanted.has(shop) and not w.town.queue.is_empty() and w.town.queue[0].get("ready", false):      # who is at the counter, so a joiner can serve them
		var c: Dictionary = w.town.queue[0]
		head = {"cid": c.n.get_instance_id(), "what": w.town.carrying(c).to_lower() if not c.has("card") else w.town.carrying(c), "bill": w.town.bill(c), "price": int(c.get("price", 0)), "exact": c.get("exact", false), "kind": String(c.get("kind", "browser")),
			"goods": c.get("goods", []), "behind": w.town.queue.size() - 1}
		if c.has("card"): head["card"] = c.card
		w.town.counter_ready(c)                                          # a joiner gets the whole counter: who this is, what they think of the shop, and how the haggling stands
		for k in ["also", "also_gold", "also_words", "lot", "who", "open", "limit", "margin", "pat", "pat0", "settled", "deal", "greeted", "chatted", "names", "crossed", "said", "line", "fond", "came", "want", "isle", "last", "drop", "pickup", "entrant", "ename"]:      # 0.90.0: and a repair
			if c.has(k): head[k] = c[k]
		head["perks"] = [G.perk("read_room") > 0.0]; if c.has("card"): head["worth"] = G.lot_worth(c)
	for a in wanted:
		if wanted[a] != folk_to.get(a, []): folk_to[a] = wanted[a]; folk_n.clear()      # someone new is looking: they are told everything
		var list: Array = by.get(a, []); var ids := PackedInt64Array(list.map(func(e): return int(e[0]))); var parts := _parts(list, 1000 - ids.size() * 8)
		for id in wanted[a]:
			for part in parts: _count("folk", [a, ids, part]); folk_.rpc_id(id, a, ids, part)
			if a == shop and hash(head) != till_h or t_till <= 0.0: till_.rpc_id(id, head if a == shop else {})
	if wanted.has(shop): till_h = hash(head)
	t_till = 1.0 if t_till <= 0.0 else t_till - 0.1
var folk_n := {}; var folk_to := {}; var till_h := 0; var t_till := 0.0
@rpc("authority", "reliable")
func till_(head: Dictionary) -> void: till = head

## 0.93.0: the townsfolk and the creatures go as snapshots that may be lost (each one says everything): sent reliably, ten times a second
## and many kilobytes each, on a line that dropped a packet they queued up behind one another, and what a player built or hung on the
## wall (sent reliably too) waited behind them for seconds.
@rpc("authority", "unreliable_ordered", "call_remote", 2)
func folk_(a: String, ids: PackedInt64Array, np: Array) -> void:
	var w = world()
	if w == null or a != area(): return
	for f in np:
		var id := int(f[0]); var s = mirror.get(id)
		if not is_instance_valid(s):
			if f[4] == null: continue                                    # how they look comes with one of the next
			s = Sprite2D.new(); s.set_meta("net_mirror", true); s.position = f[2]; w.ents.add_child(s); mirror[id] = s
		s.set_meta("to", f[2]); s.flip_h = bool(f[3])
		if s.texture != null: TownLife.lantern(w, s, String(s.texture.resource_path))
		if f[4] == null: s.frame = mini(int(f[1]), s.hframes * s.vframes - 1); continue
		var x: Array = f[4]; var e := [id, x[0], x[1], x[2], int(f[1]), f[2], f[3], x[3], x[4], x[5], x[6], x[7], x[8], x[9]]; var h := hash(x)
		if int(s.get_meta("as", 0)) == h: s.frame = int(f[1]); continue
		var seat := String(e[1]).begins_with("seat:")
		var bench := String(e[1]).begins_with("bench:")      # 1.10.0: someone sitting on a bench in the town
		if not art_ok(String(e[1]).trim_prefix("seat:").trim_prefix("bench:")): continue
		s.set_meta("as", h)
		s.texture = Town.seated_tex(String(e[1]).substr(5))[0] if seat else (TownLife.bench_tex(String(e[1]).substr(6)) if bench else load(String(e[1]))); s.centered = not seat; s.hframes = int(e[2]); s.vframes = int(e[3]); s.frame = int(e[4]); s.self_modulate = e[7]; s.offset = e[8]; s.scale = e[9]
		if float(e[13]) != float(s.get_meta("vary", -2.0)): Looks.vary(s, String(e[1]).trim_prefix("seat:").trim_prefix("bench:"), float(e[13]))
		var labs: Array = e[10]
		if (e[11] as Array).is_empty(): s.remove_meta("talk")
		else: s.set_meta("talk", e[11])
		var mks: Array = e[12] if e.size() > 12 else []                  # 0.90.0: a mark over this customer (the heart of one the Snack Bar served), kept beside them
		var mk = mirror_mark.get(id)
		if mks.is_empty():
			if is_instance_valid(mk): mk.queue_free()
			mirror_mark.erase(id)
		else:
			if not is_instance_valid(mk): mk = Sprite2D.new(); mk.scale = Vector2(0.5, 0.5) * Vector2(e[9]); mk.z_index = 2; w.ents.add_child(mk); mirror_mark[id] = mk
			mk.texture = DB.icon(String(mks[0][0])); mk.set_meta("by", Vector2(mks[0][1]) * Vector2(e[9])); mk.position = s.position + Vector2(mk.get_meta("by"))
		while s.get_child_count() > labs.size(): var old = s.get_child(s.get_child_count() - 1); s.remove_child(old); old.queue_free()
		for i in labs.size():
			var l: Label
			if i < s.get_child_count(): l = s.get_child(i)
			else:
				l = Label.new(); l.theme = DB.theme; l.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); l.add_theme_color_override("font_outline_color", Color("1a1420")); l.add_theme_constant_override("outline_size", 4)
				l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.z_index = 20; var bar := ColorRect.new(); bar.name = "wait"; bar.position = Vector2(2, 15); bar.size = Vector2(20, 2); l.add_child(bar); s.add_child(l)
			var d: Array = labs[i]; l.text = String(d[0]); l.position = d[1]; l.size = d[2]; l.add_theme_font_size_override("font_size", int(d[3])); l.add_theme_color_override("font_color", d[4])
			var b: ColorRect = l.get_node("wait"); b.visible = float(d[5]) >= 0.0; b.size.x = maxf(0.0, float(d[5])); b.color = d[6]; b.position.x = maxf(24.0, l.size.x) / 2.0 - 10.0
			var lm: Array = d[7] if d.size() > 7 else []; var ic = l.get_node_or_null("icon")      # 0.90.0
			if lm.is_empty() and ic != null: ic.queue_free()
			elif not lm.is_empty():
				if ic == null: ic = Sprite2D.new(); ic.name = "icon"; l.add_child(ic)
				ic.texture = Town.mark_tex(String(lm[0])); ic.position = lm[1]
			var wk: Array = d[8] if d.size() > 8 else []; var wr = l.get_node_or_null("wants")      # 0.90.0: the icons over a customer of what they are buying
			if wr != null and (wk.is_empty() or wr.get_meta("kinds", []) != wk): l.remove_child(wr); wr.queue_free(); wr = null
			if wr == null and not wk.is_empty(): wr = Town.wants_row(wk, maxf(24.0, l.size.x)); l.add_child(wr)
	for id in mirror.keys():
		if not ids.has(id):
			if is_instance_valid(mirror[id]): mirror[id].queue_free()
			mirror.erase(id)
			if is_instance_valid(mirror_mark.get(id)): mirror_mark[id].queue_free()
			mirror_mark.erase(id)

@rpc("any_peer", "reliable")
func sale_(what: String, cid: int, price: int, text: String) -> void:
	if not _known(): return
	## A joiner at the counter: hold the customer while they talk, change the price they agreed, ring it up, or send them away.
	var w = world(); var from := multiplayer.get_remote_sender_id()
	if w == null or not is_host: return
	for c in w.town.queue:
		if is_instance_valid(c.n) and c.n.get_instance_id() == cid:
			air_on(SHOP)                                                # 2.1.0: the gold that rises, the till and what the customer says are seen and heard by whoever served them, too
			match what:
				"hold": c["serving"] = 1.2
				"name", "greet", "chat", "ask":
					w.town.counter_do(c, what, price, text)                 # said by a joiner, done here where the customer is
					if not w.town.queue.has(c): told_.rpc_id(from, "toast", [w.town.last_gone, "house"])      # (asked for far too much, they left)
				"sell":
					w.town.serve(c, price, true, String(peers.get(from, {}).get("name", "A friend")))      # at the price agreed here, whatever the joiner's screen last showed
					told_.rpc_id(from, "toast", [w.town.last_sale, "gold"])
				"out": w.town.walk_out(c, text)
			air_off(); return

@rpc("any_peer", "reliable")
func talk_(kind: String, i: int) -> void:
	if not _known(): return
	## A joiner spoke to one of the staff or someone in the street: they turn to that player and answer them.
	var w = world(); var from := multiplayer.get_remote_sender_id()
	if w == null or not is_host or not peers.has(from) or (peers[from].av as Dictionary).is_empty(): return
	var at: Vector2 = peers[from].av.p; var line := ""
	if kind == "w" and i >= 0 and i < w.town.walkers.size(): line = w.town.gossip_line(i, at)
	elif kind == "f" and i >= 0 and i < w.town.folk.size(): line = w.town.talk_line(i, at)
	if line != "": told_.rpc_id(from, "toast", [line, "house"])

func fx(k: String, pos: Vector2, cfg: Dictionary) -> void:
	## This player used an ability: the others here see and hear it. Only the picture is sent; what it does is done in the caster's game.
	if not on: return
	var c := {}
	for key in cfg:
		if not String(key) in ["owner_p", "owner_c"]: c[key] = cfg[key]
	for id in here(): fx_.rpc_id(id, k, pos, c)

@rpc("any_peer", "reliable")
func fx_(k: String, pos: Vector2, c: Dictionary) -> void:
	if not _known(): return
	var w = world(); var from := multiplayer.get_remote_sender_id()
	if w == null or not peers.has(from) or not is_instance_valid(peers[from].get("node")) or not DB.SKILL_FX.has(k): return
	var cfg := {}
	for key in c:
		if String(key) in ["rank", "dmg", "radius", "dir", "to"]: cfg[key] = c[key]      # nothing else is taken from another machine
	cfg["echo"] = true; cfg["owner_p"] = peers[from].node
	if k == "mark":
		var best = null; var bd := 48.0
		for o in w.creatures:
			if is_instance_valid(o) and o.state != Creature.S_DEAD and o.position.distance_to(pos) < bd: bd = o.position.distance_to(pos); best = o
		if best == null: return
		cfg["owner_c"] = best
	fx_seen[k] = int(fx_seen.get(k, 0)) + 1; SkillFx.cast(w, k, pos, cfg)

func chop(i: int) -> void:
	## This player struck a tree or a rock: the others here see it shake, and it wears down for them too.
	if not on: return
	for id in here(): chop_.rpc_id(id, i)

@rpc("any_peer", "reliable")
func chop_(i: int) -> void:
	if not _known(): return
	var w = world()
	if w != null and w.prop_at.has(i) and w.prop_at[i].alive: Sfx.src = Vector2((i % World.N) * 16 + 8, (i / World.N) * 16 + 8); w._damage_prop(i, w.prop_at[i], true); Sfx.src = Vector2.INF      # someone else's axe: heard from where the tree is

@rpc("any_peer", "unreliable_ordered", "call_remote", 3)
func ents_(a: String, run: bool, ids: PackedStringArray, pids: PackedStringArray, cl: Array, pl: Array, gl: Array) -> void:
	if not _known(): return
	var w = world(); var from := multiplayer.get_remote_sender_id()
	if w == null or a != area(): return
	hushed += 1
	if run and int(owners.get(a, 0)) == from and not mine():
		for e in cl:
			var id := String(e[0]); var c = cre.get(id)
			if not is_instance_valid(c):
				if e[1] == null or not DB.species.has(String(e[1].get("sp", ""))): continue                               # what it is comes with one of the next
				c = Creature.new(); c.world = w; c.inst = (e[1] as Dictionary).duplicate(true); c.puppet = true; c.net_id = id; c.position = e[2]; c.net_pos = e[2]; w.ents.add_child(c); w.creatures.append(c); cre[id] = c
				if c.inst.get("boss", false): w.boss = c
			elif e[1] != null and c.puppet: c.inst.merge((e[1] as Dictionary), true)
			c.net_take(e)
		for id in cre.keys():
			var c = cre[id]
			if not is_instance_valid(c): cre.erase(id)
			elif c.puppet and not ids.has(id) and c.state != Creature.S_DEAD: c.queue_free(); cre.erase(id)
		w.net_lurk(gl)
	for e in pl:
		var id := String(e[0])
		if not is_instance_valid(pik.get(id)):
			var p := Pickup.new(); p.world = w; p.item = String(e[1]); p.inst = e[2]; p.position = e[3]; p.puppet = true; p.net_id = id; p.net_from = from; w.ents.add_child(p); pik[id] = p
		elif pik[id].puppet: pik[id].net_from = from; if pik[id].position.distance_to(e[3]) > 30.0: pik[id].position = e[3]
	for id in pik.keys():
		var p = pik[id]
		if not is_instance_valid(p): pik.erase(id)
		elif p.puppet and p.net_from == from and not pids.has(id): p.queue_free(); pik.erase(id)
	hushed -= 1

func hit(c, dmg: float, knock: Vector2, crit: bool, el: String, part := 1.0) -> void:
	## This player struck a creature another game runs.
	var o := int(owners.get(area(), 0))
	if o != 0 and o != me: hit_.rpc_id(o, c.net_id, dmg, knock, crit, el, part)

@rpc("any_peer", "reliable")
func hit_(id: String, dmg: float, knock: Vector2, crit: bool, el: String, part := 1.0) -> void:
	if not _known(): return
	var c = cre.get(id)
	if is_instance_valid(c) and not c.puppet and is_finite(dmg) and knock.is_finite(): Creature.blow_part = clampf(part, 0.0, 1.0) if is_finite(part) else 1.0; Creature.told = true; c.take_hit(maxf(0.0, dmg), knock, crit, el); Creature.told = false; Creature.blow_part = 1.0

func afflict(c, what: String, a: float, b: float) -> void:
	## This player did something to a creature another game runs: stunned it, poisoned it, marked it, dragged it.
	var o := int(owners.get(area(), 0))
	if o != 0 and o != me: afflict_.rpc_id(o, c.net_id, what, a, b)

@rpc("any_peer", "reliable")
func afflict_(id: String, what: String, a: float, b: float) -> void:
	if not _known(): return
	var c = cre.get(id)
	if is_instance_valid(c) and not c.puppet: c.afflict(what, a, b)

var shape := {}                 # what is going off, while a creature's blow is being dealt (NetShow.inside)
func hurt(peer: int, dmg: float, from: Vector2, status: Dictionary = {}, by := "") -> void:
	hurt_.rpc_id(peer, dmg, from, status, by, NetShow.warn(shape))
@rpc("any_peer", "reliable")
func shove_(v: Vector2) -> void:
	if not _known(): return
	## Thrown back by the blow that has just landed: not if it missed.
	var w = world()
	if w != null and not w.player.dead and w.player.unhurt < 0.12 and w.player.hold_t <= 0.0: w.player.knock = v.limit_length(420.0)

@rpc("any_peer", "reliable")
func hurt_(dmg: float, from: Vector2, status: Dictionary, by: String, e: Dictionary) -> void:
	if not _known(): return
	## Another game's creature has struck at this hero, as that game sees it. Whether it found them is settled here: where they stand, whether they guard, parry or
	## dash. What struck is known by name, so a parry stuns it, thorns bite it and its fire burns, as they do for whoever runs it.
	var w = world(); var st := {}
	for k in ["net", "slow", "pull"]:                                  # only what an enemy's ability can do, and never for longer than they do it
		if status.has(k): st[k] = clampf(float(status[k]), 0.0, 4.0)
	if w == null or w.player.dead or (not e.is_empty() and not NetShow.inside(e, w.player.position)): return
	var c = cre.get(by); w.player.take_hit(dmg, from, c if is_instance_valid(c) else null, st)

func tell(kind: String, args: Array) -> void:
	## Something happened here that the others in this place should see too.
	if not on or not relay or hushed > 0 or (kind == "num" and air != OFF): return
	if kind == "num" and is_host:                                      # what is said in the shop or the street is for whoever is standing there, wherever the host is
		var w = world(); var a := _area_of(w, args[0]) if w != null else ""
		if a != area() and (a == "z%d" % World.SHOP_SLOT or a == "city"):
			for id in peers:
				if String(peers[id].get("area", "")) == a: told_.rpc_id(id, kind, args)
			return
	if not mine(): return
	for id in here(): told_.rpc_id(id, kind, args)

@rpc("any_peer", "reliable")
func told_(kind: String, args: Array) -> void:
	if not _known(): return
	var w = world()
	if w == null: return
	relay = false
	match kind:
		"num": w.number(args[0], args[1], args[2], args[3])
		"thrown":
			if String(args[0]) in ["net", "harpoon"]: Thrown.cast(w, String(args[0]), args[1], args[2])
		"puff": w.puff(args[0], mini(int(args[1]), 12), args[2], float(args[3]), float(args[4]))
		"die":
			var c = cre.get(String(args[0]))
			if is_instance_valid(c):
				if Time.get_ticks_msec() - c.struck_at < 1500: air_on(HERO); w.player.kn.fell(c, c.position + Vector2(0, -c.radius)); air_off()      # 1.9.0: yours, though another game ran it
				c.net_die()
			G.add_xp(int(args[1]))                                       # a kill counts for everyone who was there
			var w_k = world()
			if w_k != null and w_k.player != null: w_k.player.on_kill()
		"shot":                                                       # 0.88.0: drawn as the shot the host's creature fired (ShotLook)
			var p := Projectile.new(); p.world = w; p.position = args[0]; p.vel = args[1]; p.col = args[2]; p.look = String(args[3]) if ShotLook.LOOKS.has(String(args[3])) else "wisp"; p.shown = true
			p.dmg = float(args[4]); p.source = cre.get(String(args[5])); p.life = float(args[6])      # 1.9.0: it can strike the hero of this game, and only them: each player is hit by the shots they see
			if is_instance_valid(p.source) and p.source.ghost != null: p.fight = p.source.ghost
			w.ents.add_child(p)
		"toast": G.toast.emit(String(args[0]).substr(0, 200), String(args[1]))
	relay = true

func passes_tell(open: Array) -> void:
	## Which gates in the ridges stand open in this game: said to everyone playing, wherever they are. A pass open for one is open for all.
	if on and not open.is_empty(): passes_.rpc(open)

@rpc("any_peer", "reliable")
func passes_(open: Array) -> void:
	if not _known(): return
	var w = world()
	if w == null: return
	for k in open: w.pass_open(int(k), false, false)

func ask_spawn(inst: Dictionary, pos: Vector2) -> void:
	## Something should appear here (a camp's guards, a boss in its lair), and another game runs this place: ask it.
	var o := int(owners.get(area(), 0))
	if o != 0 and o != me: spawn_.rpc_id(o, inst, pos)

@rpc("any_peer", "reliable")
func spawn_(inst: Dictionary, pos: Vector2) -> void:
	if not _known(): return
	var w = world()
	if w == null or not mine() or not DB.species.has(String(inst.get("sp", ""))): return
	var tag := String(inst.get("tag", ""))
	if tag != "":                                                      # one of a kind: not twice
		for c in w.creatures:
			if is_instance_valid(c) and String(c.inst.get("tag", "")) == tag and c.state != Creature.S_DEAD: return
	var c2 = w.spawn_creature(inst, pos)
	if inst.get("rush", false): c2.aggro = true; c2.state = Creature.S_CHASE; c2.cd = 0.6      # (out of a nest, or a trap: straight at you)
	if inst.get("boss", false): w.boss = c2

func take(p) -> void:
	if p.net_from != 0 and p.net_from != me: take_.rpc_id(p.net_from, p.net_id)

@rpc("any_peer", "reliable")
func take_(id: String) -> void:
	if not _known(): return
	var p = pik.get(id)
	if not is_instance_valid(p) or p.puppet or p.is_queued_for_deletion(): return
	took_.rpc_id(multiplayer.get_remote_sender_id(), String(p.item), p.inst); p.queue_free(); pik.erase(id)

@rpc("any_peer", "reliable")
func took_(item: String, inst: Dictionary) -> void:
	if not _known(): return
	var w = world()
	if w == null: return
	var tmp := Pickup.new(); tmp.world = w; tmp.item = item; tmp.inst = inst; tmp.position = w.player.position; tmp.age = 1.0
	if not tmp._collect(): w.drop_item(item, w.player.position + Vector2(0, 14), inst); tmp.free()      # no room for it: it falls at your feet again

# ------------------------------------------------------------------ every frame
func _process(dt: float) -> void:
	_airs.clear(); air = OFF; hushed = 0; _seek_tick(dt)
	var w = world()
	if not on or multiplayer.multiplayer_peer == null:
		if w != null and not get_tree().paused and w.freeze <= 0.0 and not (w.hud != null and w.hud.window_open()): beat += dt
		return
	if not is_host and w != null and _up < 1200:
		_up += 1
		if _up == 1200: _patient(1, 30)                              # the world is up and running: an ordinary watch on the line from here (1.17.0: after twenty seconds of it, not two)
	var fix := clampf(_beat_far, -0.3 * dt, 0.3 * dt); beat += dt + fix; _beat_far -= fix
	if w == null: return
	if is_host:
		t_beat -= dt
		if t_beat <= 0.0:
			t_beat = 1.0; beat_.rpc(beat)
			for id in peers: if int(peers[id].get("up", 0)) > 0 and not peers[id].has("watched") and Time.get_ticks_msec() - int(peers[id].up) > 20000: peers[id]["watched"] = true; _patient(id, 30)
	_send_said()
	var a := area()
	if a != last_area:                                                 # this player has gone somewhere else: what was shown of the last place is not here
		_left(last_area); last_area = a; cre.clear(); pik.clear(); till = {}
		if is_host: _assign()
		for k in mirror:
			if is_instance_valid(mirror[k]): mirror[k].queue_free()
		mirror.clear()
	t_av -= dt
	if t_av <= 0.0:
		t_av = 0.066 if w.player.state == Player.MOVE else 0.033      # 1.9.0: twice as often in the middle of a blow or a dash, so it looks as quick as it is
		_send_av(t_av)
		if is_host: _assign()
	_puppets()
	for id in mirror:                                                 # 1.9.0: the people of the town walk, not hop from place to place
		var s = mirror[id]
		if is_instance_valid(s) and s.has_meta("to"):
			var to_: Vector2 = s.get_meta("to"); s.position = to_ if s.position.distance_to(to_) > 60.0 else s.position.lerp(to_, 1.0 - exp(-dt * 14.0))
			if is_instance_valid(mirror_mark.get(id)): mirror_mark[id].position = s.position + Vector2(mirror_mark[id].get_meta("by", Vector2.ZERO))
	t_ops -= dt
	if t_ops <= 0.0: t_ops = 0.12; _send_ops()
	t_ent -= dt
	if t_ent <= 0.0:
		t_ent = 0.1; _tidy(); _send_ents(); _send_folk(); _adopt()
		if client():                                                     # the townsfolk are the host's: this game's own stand-ins are not shown
			for n in w.ents.get_children():
				if n is Sprite2D and n.texture != null and not n.has_meta("net_mirror") and String(n.texture.resource_path).contains("/actors/"): n.visible = false
	t_rec -= dt
	if t_rec <= 0.0 and client(): t_rec = 6.0; w.store_player(); record_.rpc_id(1, uid, G.state.player)
