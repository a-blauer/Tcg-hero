class_name NetMeet
extends Node
## 1.9.0: how friends find each other. A shop has one short code (ABCD-EFGH) for good. The host's game leaves word of where it can be reached under that
## code, the friend's game picks it up, and both knock on each other's router at the same moment, so most home routers let them through with nothing to set up.
##
##  - Word is left with a public message board (BOARD, ntfy.sh: free, no account, each note kept twelve hours). The board only ever sees scrambled text
##    under a scrambled name: both are made from the code, and only someone who has the code can read them.
##  - Each side asks a public STUN server how the internet sees it (its address and port), from the very port it will play on.
##  - On one home network none of that is needed: a host says "here I am" to the network every second or so, and the Play Together screen lists it.
## Nothing is sent anywhere until a player hosts, opens the Play Together screen, or joins. The older long code and a typed address still work.
const BOARD := "https://ntfy.sh"
const STUN := [["stun.l.google.com", 19302], ["stun.cloudflare.com", 3478]]
const BEACON := 24566
signal word(d: Dictionary)      # a note was read under the code we listen to
var code := ""
var hosting := false
var seen := {}                  # how the internet sees this computer: {"a": address, "p": port, "from": the port asked from}
var near := {}                  # games on this network: address -> {"n", "by", "v", "p", "k", "topic", "at"}
var card := {}                  # what the host leaves word of
var _http: HTTPClient; var _http_state := 0; var _line := ""; var _again := 0.0; var _since := ""; var _host := ""; var _port := 443; var _tls := true
var _shout: PacketPeerUDP; var _ear: PacketPeerUDP; var _t_shout := 0.0; var _t_keep := 0.0; var _t_post := 0.0
var _punch: Array = []          # [address, port, how many more, when]
var _th: Thread; var _stun_at := ["", 0]
var read_ok := false            # the board has answered

static func board() -> String: var e := OS.get_environment("TCG_BOARD"); return e if e != "" else BOARD
static func stuns() -> Array:
	var e := OS.get_environment("TCG_STUN"); return STUN if e == "" else [[e.get_slice(":", 0), int(e.get_slice(":", 1))]]

# ------------------------------------------------------------------ the code
static func new_code() -> String:
	var s := ""
	for i in 8: s += Net.CODE_ABC[randi() % 32]
	return s.substr(0, 4) + "-" + s.substr(4)
static func tidy(t: String) -> String:
	## What was typed, as a short code; "" if it is not one.
	var s := t.to_upper().replace("-", "").replace(" ", "").replace("O", "0").replace("I", "1").replace("L", "1")
	if s.length() != 8: return ""
	for ch in s: if Net.CODE_ABC.find(ch) < 0: return ""
	return s.substr(0, 4) + "-" + s.substr(4)
static func topic(c: String) -> String: return "tcgh-" + NetLink.mac_of(NetLink.secret(c), "topic".to_utf8_buffer()).hex_encode().substr(0, 40)
static func _lock(c: String, d: Dictionary) -> String:
	var raw := JSON.stringify(d).to_utf8_buffer(); var pad := 16 - raw.size() % 16
	for i in pad: raw.append(pad)
	var iv := Crypto.new().generate_random_bytes(16); var a := AESContext.new(); a.start(AESContext.MODE_CBC_ENCRYPT, NetLink.mac_of(NetLink.secret(c), "note".to_utf8_buffer()), iv); var out := iv + a.update(raw); a.finish()
	return Marshalls.raw_to_base64(out + NetLink.mac_of(NetLink.secret(c), "signed".to_utf8_buffer() + out))
static func _unlock(c: String, t: String) -> Dictionary:
	var raw := Marshalls.base64_to_raw(t)
	if raw.size() < 64 or raw.size() % 16 != 0 or not NetLink.same(raw.slice(raw.size() - 32), NetLink.mac_of(NetLink.secret(c), "signed".to_utf8_buffer() + raw.slice(0, raw.size() - 32))): return {}
	raw = raw.slice(0, raw.size() - 32)
	var a := AESContext.new(); a.start(AESContext.MODE_CBC_DECRYPT, NetLink.mac_of(NetLink.secret(c), "note".to_utf8_buffer()), raw.slice(0, 16)); var out := a.update(raw.slice(16)); a.finish()
	var pad := out[-1]
	if pad < 1 or pad > 16: return {}
	var j := JSON.new()
	return j.data if j.parse(out.slice(0, out.size() - pad).get_string_from_utf8()) == OK and j.data is Dictionary else {}

# ------------------------------------------------------------------ how the internet sees us
static func _ask_stun(from_port: int, wait_ms: int) -> Dictionary:
	## Blocks for up to wait_ms: always called from a thread. {} if nobody answered.
	var ask := PackedByteArray([0, 1, 0, 0, 0x21, 0x12, 0xA4, 0x42]); for i in 12: ask.append(randi() % 256)
	var to: Array = []
	for s in stuns():
		var ip := IP.resolve_hostname(String(s[0]), IP.TYPE_IPV4)
		if ip != "": to.append([ip, int(s[1])])
	var u := PacketPeerUDP.new()
	if _off or to.is_empty() or u.bind(from_port, "0.0.0.0") != OK: return {}
	var t0 := Time.get_ticks_msec(); var next := 0
	while not _off and Time.get_ticks_msec() - t0 < wait_ms:
		if Time.get_ticks_msec() - t0 >= next:
			next += 250
			for q in to: u.set_dest_address(String(q[0]), int(q[1])); u.put_packet(ask)
		while u.get_available_packet_count() > 0:
			var r := u.get_packet()
			if r.size() < 28 or r[0] != 1 or r[1] != 1: continue
			var i := 20
			while i + 4 <= r.size():
				var kind := r[i] << 8 | r[i + 1]; var n := r[i + 2] << 8 | r[i + 3]
				if kind in [0x0020, 0x0001] and n >= 8 and i + 12 <= r.size():
					var x := kind == 0x0020; var p := (r[i + 6] << 8 | r[i + 7]) ^ (0x2112 if x else 0); var m := [0x21, 0x12, 0xA4, 0x42] if x else [0, 0, 0, 0]
					var who := u.get_packet_ip(); var wp := u.get_packet_port(); u.close()
					return {"a": "%d.%d.%d.%d" % [r[i + 8] ^ m[0], r[i + 9] ^ m[1], r[i + 10] ^ m[2], r[i + 11] ^ m[3]], "p": p, "from": from_port, "stun": [who, wp]}
				i += 4 + n + (4 - n % 4) % 4
		OS.delay_msec(10)
	u.close(); return {}
static var _off := false        # called off: whoever is asking must let go of the port
func scout(from_port: int) -> void:
	## Finds out how the internet sees a port of ours, aside, before that port is played on.
	if _th != null and _th.is_started():
		if _th.is_alive(): return
		_th.wait_to_finish()
	_off = false; seen = {}; _th = Thread.new(); _th.start(_ask_stun.bind(from_port, 1400))
func scouted() -> bool: return _th == null or not _th.is_alive()
func scout_done() -> Dictionary:
	## What it found. Waits for it if it is still asking (a second at most).
	if _th != null and _th.is_started():
		var t0 := Time.get_ticks_msec()
		while _th.is_alive() and Time.get_ticks_msec() - t0 < 1700: OS.delay_msec(5)
		_off = true
		if _th.is_alive(): _lost.append(_th); _th = null; return seen      # still looking up a name, with no internet: it lets go by itself
		var r = _th.wait_to_finish(); _th = null; seen = r if r is Dictionary else {}
	return seen
var _lost: Array = []

# ------------------------------------------------------------------ hosting
func host_open(c: String, what: Dictionary) -> void:
	code = c; hosting = true; card = what; _t_post = 0.0; _t_shout = 0.0; _t_keep = 10.0; _listen(true)
func host_word(more: Dictionary) -> void: card.merge(more, true); _t_post = minf(_t_post, 0.2)
func close() -> void:
	if hosting and code != "": _post({"k": "shut", "t": int(Time.get_unix_time_from_system())})
	hosting = false; code = ""; card = {}; _punch.clear(); _hang_up()
	if _shout != null: _shout.close(); _shout = null

# ------------------------------------------------------------------ the board
func _post(d: Dictionary) -> void:
	var h := HTTPRequest.new(); h.timeout = 8.0; add_child(h); h.request_completed.connect(func(_r, st, _h, _b): read_ok = read_ok or st == 200; h.queue_free())
	if h.request(board() + "/" + topic(code), ["Cache: yes", "Firebase: no", "User-Agent: TCGHero"], HTTPClient.METHOD_POST, _lock(code, d)) != OK: h.queue_free()
func _listen(only_new: bool) -> void:
	_hang_up(); _since = str(int(Time.get_unix_time_from_system()) - 5) if only_new else "12h"; _again = 0.0; _http_state = 1
func _hang_up() -> void:
	if _http != null: _http.close()
	_http = null; _http_state = 0; _line = ""
func listen_to(c: String) -> void: code = c; hosting = false; _listen(false)
func knock(at: Dictionary) -> void: _post({"k": "knock", "a": at.get("a", ""), "p": at.get("p", 0), "help": at.get("help", 0), "t": int(Time.get_unix_time_from_system())})

func _talk(dt: float) -> void:
	## Keeps one long line open to the board and reads what is left under the code, a note to a line.
	if _http_state == 0: return
	if _again > 0.0: _again -= dt; return
	if _http == null:
		var b := board(); _tls = b.begins_with("https"); var rest := b.get_slice("://", 1); _host = rest.get_slice(":", 0); _port = int(rest.get_slice(":", 1)) if rest.contains(":") else (443 if _tls else 80)
		_http = HTTPClient.new()
		if _http.connect_to_host(_host, _port, TLSOptions.client() if _tls else null) != OK: _http = null; _again = 5.0; return
		_line = ""
	_http.poll()
	match _http.get_status():
		HTTPClient.STATUS_CONNECTED:
			if _http_state == 1: _http_state = 2; _http.request(HTTPClient.METHOD_GET, "/%s/json?since=%s" % [topic(code), _since], ["User-Agent: TCGHero"])
			else: _drop(2.0)
		HTTPClient.STATUS_BODY:
			if _http.get_response_code() != 200: _drop(20.0); return
			read_ok = true; _line += _http.read_response_body_chunk().get_string_from_utf8()
			while _line.contains("\n"):
				var cut := _line.find("\n"); var one := _line.substr(0, cut); _line = _line.substr(cut + 1); var j := JSON.new()
				if j.parse(one) != OK or not (j.data is Dictionary) or String(j.data.get("event", "")) != "message": continue
				_since = String(j.data.get("id", _since)); var d := _unlock(code, String(j.data.get("message", "")))
				if not d.is_empty(): _read(d)
		HTTPClient.STATUS_RESOLVING, HTTPClient.STATUS_CONNECTING, HTTPClient.STATUS_REQUESTING: pass
		_: _drop(4.0)
func _drop(secs: float) -> void:
	if _http != null: _http.close()
	_http = null; _http_state = 1; _again = secs
func _read(d: Dictionary) -> void:
	if hosting:
		if String(d.get("k", "")) != "knock" or absf(Time.get_unix_time_from_system() - float(d.get("t", 0))) > 90.0: return
		if String(d.get("a", "")).is_valid_ip_address() and int(d.get("p", 0)) > 1023 and _punch.size() < 8: _punch.append([String(d.a), int(d.p), 24, 0.0])
		if int(d.get("help", 0)) == 1: Net._open_way()
	else: word.emit(d)

# ------------------------------------------------------------------ on this network
func look_round(yes: bool) -> void:
	## The Play Together screen: hear the games on this network.
	if _ear != null: _ear.close(); _ear = null
	near.clear()
	if yes and OS.get_environment("TCG_NOLAN") == "":
		_ear = PacketPeerUDP.new()
		if _ear.bind(BEACON, "0.0.0.0") != OK: _ear = null

func _process(dt: float) -> void:
	_talk(dt)
	if _ear != null:
		while _ear.get_available_packet_count() > 0:
			var t := _ear.get_packet().get_string_from_utf8(); var ip := _ear.get_packet_ip(); var j := JSON.new()
			if t.begins_with("TCGH1") and j.parse(t.substr(5)) == OK and j.data is Dictionary: var d: Dictionary = j.data; d["at"] = Time.get_ticks_msec(); near[ip] = d
		for ip in near.keys(): if Time.get_ticks_msec() - int(near[ip].at) > 4500: near.erase(ip)
	if not hosting: return
	var peer: ENetMultiplayerPeer = Net.enet()
	if peer == null or peer.host == null: return
	_t_post -= dt
	if _t_post <= 0.0: _t_post = 3600.0; var w := card.duplicate(); w["k"] = "open"; w["t"] = int(Time.get_unix_time_from_system()); _post(w)      # the board keeps a note twelve hours: it is written afresh every hour
	_t_shout -= dt
	if _t_shout <= 0.0:
		_t_shout = 1.2
		if _shout == null: _shout = PacketPeerUDP.new(); _shout.set_broadcast_enabled(true)
		var say := ("TCGH1" + JSON.stringify({"n": card.get("n", ""), "by": Net.my_name, "v": card.get("v", ""), "p": Net.PORT, "k": Net.peers.size() + 1, "topic": topic(code)})).to_utf8_buffer()
		for to in ["255.255.255.255"] + (["127.0.0.1"] if OS.get_environment("TCG_BOARD") != "" else []): _shout.set_dest_address(to, BEACON); _shout.put_packet(say)
	_t_keep -= dt
	if _t_keep <= 0.0 and seen.has("stun"): _t_keep = 15.0; var ask := PackedByteArray([0, 1, 0, 0, 0x21, 0x12, 0xA4, 0x42, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]); peer.host.socket_send(String(seen.stun[0]), int(seen.stun[1]), ask)      # the way out stays open as long as something goes through it now and then
	for q in _punch.duplicate():
		q[3] = float(q[3]) - dt
		if float(q[3]) <= 0.0: q[3] = 0.25; q[2] = int(q[2]) - 1; peer.host.socket_send(String(q[0]), int(q[1]), PackedByteArray([255, 255, 255, 255]))
		if int(q[2]) <= 0: _punch.erase(q)

func _exit_tree() -> void:
	_off = true
	for t in _lost + [_th]: if t != null and t.is_started(): t.wait_to_finish()
