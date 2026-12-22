class_name NetLink
extends MultiplayerPeerExtension
## 1.9.0: the line between two players' games, locked. It is the engine's own network link (ENet) with everything that goes over it sealed: scrambled with AES-256
## and signed with HMAC-SHA256, under keys only the two ends have. The keys come from the shop's code and a pair of random numbers made afresh for each
## connection; the code itself is never sent. Before a game is let in at all, each side proves to the other that it has the code (Net._auth, over the
## engine's own authentication step): until then nothing else it sends is read. A packet that was not sealed by the other end, or that is sent a second
## time, is thrown away.
const MAC := 16
var e := ENetMultiplayerPeer.new()
var keys := {}                  # peer -> {"oe", "om": what we seal with, "ie", "im": what we open with, "n": how many we have sent, "top", "had": what has come}
var ids := {}                   # who is on the other end
var inbox: Array = []           # [peer, packet, channel, mode, opened]
var _to := 0; var _ch := 0; var _mode := MultiplayerPeer.TRANSFER_MODE_RELIABLE
var thrown := 0                 # packets that did not belong (for the tests)
static var _rng := Crypto.new()

func _init() -> void:
	e.peer_connected.connect(func(id: int): ids[id] = true; peer_connected.emit(id))
	e.peer_disconnected.connect(func(id: int): ids.erase(id); keys.erase(id); peer_disconnected.emit(id))

# ------------------------------------------------------------------ keys
static var _slow := {}
static func secret(code: String) -> PackedByteArray:
	## The code, stretched: worked over many times, so that guessing codes one after another is slow.
	if not _slow.has(code):
		var h := ("TCG Hero, playing together: " + code).sha256_buffer(); var ctx := HashingContext.new()
		for i in 60000: ctx.start(HashingContext.HASH_SHA256); ctx.update(h); h = ctx.finish()
		_slow[code] = h
	return _slow[code]
static func mac_of(key: PackedByteArray, what: PackedByteArray) -> PackedByteArray:
	var h := HMACContext.new(); h.start(HashingContext.HASH_SHA256, key); h.update(what); return h.finish()
static func chance(n: int) -> PackedByteArray: return _rng.generate_random_bytes(n)
static func same(a: PackedByteArray, b: PackedByteArray) -> bool: return a.size() == b.size() and _rng.constant_time_compare(a, b)
func lock(id: int, sec: PackedByteArray, host_n: PackedByteArray, join_n: PackedByteArray, hosting: bool) -> void:
	## From here on everything to and from them is sealed. Each direction has keys of its own.
	var base := mac_of(sec, "line".to_utf8_buffer() + host_n + join_n); var out := "host" if hosting else "join"; var inn := "join" if hosting else "host"
	keys[id] = {"oe": mac_of(base, (out + " seal").to_utf8_buffer()), "om": mac_of(base, (out + " sign").to_utf8_buffer()), "ie": mac_of(base, (inn + " seal").to_utf8_buffer()), "im": mac_of(base, (inn + " sign").to_utf8_buffer()), "n": 0, "top": 0, "had": {}}

func _seal(k: Dictionary, b: PackedByteArray) -> PackedByteArray:
	k.n += 1; var kind := 1; var size := b.size()
	if size > 160:
		var small := b.compress(FileAccess.COMPRESSION_ZSTD)
		if small.size() < size * 9 / 10: b = small; kind = 2
	var head := PackedByteArray(); head.resize(12); head.encode_u64(0, k.n); head.encode_u32(8, size); head.append_array(b)
	var pad := 16 - head.size() % 16; var tail := PackedByteArray(); tail.resize(pad); tail.fill(pad); head.append_array(tail)
	var iv := chance(16); var a := AESContext.new(); a.start(AESContext.MODE_CBC_ENCRYPT, k.oe, iv); var body := a.update(head); a.finish()
	var out := PackedByteArray([kind]); out.append_array(iv); out.append_array(body); out.append_array(mac_of(k.om, out).slice(0, MAC)); return out
func _open(k: Dictionary, b: PackedByteArray) -> PackedByteArray:
	## What was in it, or nothing if it is not theirs.
	var n := b.size()
	if n < 1 + 16 + 16 + MAC or (n - 1 - MAC) % 16 != 0 or not same(b.slice(n - MAC), mac_of(k.im, b.slice(0, n - MAC)).slice(0, MAC)): return PackedByteArray()
	var a := AESContext.new(); a.start(AESContext.MODE_CBC_DECRYPT, k.ie, b.slice(1, 17)); var head := a.update(b.slice(17, n - MAC)); a.finish()
	var no := head.decode_u64(0); var size := head.decode_u32(8); var pad := head[-1]
	if no + 1024 <= int(k.top) or k.had.has(no) or size > 33554432: return PackedByteArray()      # it has been here before
	k.had[no] = true; k.top = maxi(int(k.top), no)
	if k.had.size() > 2048:
		for q in k.had.keys(): if int(q) + 1024 <= int(k.top): k.had.erase(q)
	var body := head.slice(12, head.size() - pad)
	return body if b[0] == 1 else body.decompress(size, FileAccess.COMPRESSION_ZSTD)

# ------------------------------------------------------------------ what the engine asks of a line
func _poll() -> void:
	e.poll()
	while e.get_available_packet_count() > 0:
		var id := e.get_packet_peer(); var ch := e.get_packet_channel(); var md := e.get_packet_mode(); inbox.append([id, e.get_packet(), ch, md, false])
func _get_available_packet_count() -> int:
	while not inbox.is_empty():
		var q: Array = inbox[0]
		if q[4]: return inbox.size()
		var b: PackedByteArray = q[1]; var k = keys.get(q[0]); var ok := PackedByteArray()      # opened one at a time: the one before it may be the one that settles the keys
		if b.size() > 1: ok = b.slice(1) if b[0] == 0 and k == null and b.size() < 256 else (_open(k, b) if b[0] in [1, 2] and k != null else PackedByteArray())
		if ok.is_empty(): inbox.pop_front(); thrown += 1; continue
		q[1] = ok; q[4] = true; return inbox.size()
	return 0
func _get_packet_script() -> PackedByteArray: return PackedByteArray() if inbox.is_empty() else inbox.pop_front()[1]
func _put_packet_script(b: PackedByteArray) -> Error:
	var out := OK
	for id in ids.keys():
		if (_to > 0 and id != _to) or (_to < 0 and id == -_to): continue
		var k = keys.get(id); var p: PackedByteArray
		if k != null: p = _seal(k, b)
		else: p = PackedByteArray([0]); p.append_array(b)
		e.set_target_peer(id); e.transfer_channel = _ch; e.transfer_mode = _mode; Net.link_bytes += p.size(); var err := e.put_packet(p)
		if err != OK: out = err
	return out
func _get_packet_peer() -> int: return 0 if inbox.is_empty() else inbox[0][0]
func _get_packet_channel() -> int: return 0 if inbox.is_empty() else inbox[0][2]
func _get_packet_mode() -> MultiplayerPeer.TransferMode: return MultiplayerPeer.TRANSFER_MODE_RELIABLE if inbox.is_empty() else inbox[0][3]
func _get_max_packet_size() -> int: return 1 << 24
func _set_target_peer(p: int) -> void: _to = p
func _set_transfer_channel(c: int) -> void: _ch = c
func _get_transfer_channel() -> int: return _ch
func _set_transfer_mode(m: MultiplayerPeer.TransferMode) -> void: _mode = m
func _get_transfer_mode() -> MultiplayerPeer.TransferMode: return _mode
func _is_server() -> bool: return e.get_unique_id() == 1
func _is_server_relay_supported() -> bool: return true
func _get_unique_id() -> int: return e.get_unique_id()
func _get_connection_status() -> MultiplayerPeer.ConnectionStatus: return e.get_connection_status()
func _set_refuse_new_connections(y: bool) -> void: e.refuse_new_connections = y
func _is_refusing_new_connections() -> bool: return e.refuse_new_connections
func _disconnect_peer(id: int, force: bool) -> void: e.disconnect_peer(id, force)
func _close() -> void: e.close(); inbox.clear(); keys.clear(); ids.clear()
