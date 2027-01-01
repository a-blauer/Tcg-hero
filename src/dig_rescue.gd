class_name DigRescue
extends Node
## 2.1.3: whoever calls for help underground needs it, and you do something about it before they give you anything ("all it said was help and she gave me a reward. i didnt have to do
## anything... there needs to be more of a reason"). Three kinds of trouble, one for each place, always the same in a save:
##   ladder   the ladder they came down has broken: 10 wood mends it
##   beasts   creatures have them cornered, and have to be beaten first
##   pack     they dropped their pack running away. It lies in a cavern not far off, marked on your map, and has to be brought back
## Then they give you what they dug up, mark chests on your map, and climb out for good.
## Kept in Dig.st().took, so that friends share it: "h1:<who>" they have told you, "h2:<who>" what they needed is done, "<who>" they have thanked you.
const WOOD := 10
const NAMES := {"Old Perrin": "Perrin", "Nettie Cobb": "Nettie", "Digger Joe": "Joe", "Salty Finn": "Finn", "Brother Moss": "Moss", "Wilma Stone": "Wilma", "Red Harlan": "Harlan", "Hattie Marsh": "Hattie"}
const SAYS := {
	"ladder": {"ask": ["My ladder broke under me, and I can't get back up. Could you fix it? It takes 10 wood.", "Careful, that ladder is broken. I've been down here all day. 10 wood would fix it.", "I came down, and then the ladder came down. Do you have 10 wood to fix it?"],
		"wait": ["10 wood should do it. I'm not going anywhere.", "Any wood will do. I need 10 of it.", "Still 10 wood. The ladder didn't fix itself."],
		"done": ["Better than before! Take these, and I'll mark the chests I saw on your map.", "You fixed it! These are for you. I saw some chests on the way, so I'll mark them for you.", "I can go home! Please take these. And I'll put a few chests on your map."]},
	"beasts": {"ask": ["Get them away from me first!", "Watch out! They're all around me!", "I can't move while they're here. Please, get rid of them!"], "wait": [],
		"done": ["Are they gone? Take these, please. I'll mark the chests I saw on your map.", "You beat all of them! These are for you, and I'll mark some chests on your map.", "I thought that was the end of me. Take these, please. I know where some chests are, too."]},
	"pack": {"ask": ["Something chased me, and I dropped my pack about %d steps %s of here. Can you get it?", "I lost my pack running away, about %d steps %s of here. All my tools are in it.", "My pack is about %d steps %s of here. I threw it at something big. Could you get it?"],
		"wait": ["My pack is about %d steps %s of here. I marked it on your map.", "Look on your map. It's about %d steps %s of here.", "It's a brown pack with a red blanket, about %d steps %s of here."],
		"done": ["My pack! Take these, and I'll mark the chests I saw on your map.", "You found it! These are for you. I'll put some chests on your map, too.", "That's the one! Take these for the trouble. I saw some chests, so I'll mark them for you."]}}
const CALLS := {"ladder": "Hello? Is somebody there?", "beasts": "Help! They've got me cornered!", "pack": "Over here! Can you help me?"}

static func kind(cave: int) -> String: return ["ladder", "beasts", "pack"][absi(hash([int(G.state.seed), Dig.lv, cave, "trouble"])) % 3]
static func name_of(c: Dictionary) -> String:
	## What the one who needs help in a cavern is kept under, or "".
	for n in (c.things as Array).size(): if String(c.things[n].kind) == "miner": return Dig.pid("dig", "%d:%d" % [int(c.id), n])
	return ""
static func over(id: String) -> bool: return Dig.st().took.has(id)
static func told(id: String) -> bool: return Dig.st().took.has("h1:" + id)
static func who(id: String) -> Array: var i := absi(hash([id, "m", Dig.lv])) % DigThings.FOLK.size(); return DigThings.FOLK[(i + 3) % DigThings.FOLK.size()]
static func short(id: String) -> String: return String(NAMES[String(who(id)[0])])
static func done(own: DigThings, q: Dictionary) -> bool:
	## Whether what they needed is done.
	if Dig.st().took.has("h2:" + String(q.id)): return true
	if kind(int(q.cave)) != "beasts": return false
	var c: Dictionary = own.d.gen.caves[int(q.cave) - 1]
	for n in (c.folk as Array).size(): if not own.l.gone.has("%d:%d" % [int(c.id), n]): return false
	Dig.st().took["h2:" + String(q.id)] = 1; return true
static func broken(d: Dig, cave: int) -> bool:
	## Whether the ladder in this cavern lies in pieces.
	var id := name_of(d.gen.caves[cave - 1]); return id != "" and kind(cave) == "ladder" and not over(id) and not Dig.st().took.has("h2:" + id)

static func beset(rooms: DigRooms, c: Dictionary) -> void:
	## Those who have somebody cornered: worked out from where they are, and no lots drawn for it, so that nothing else in a layer moves (DigRooms.t_miner).
	if kind(int(c.id)) != "beasts": return
	var ts: Array = (c.tiles as Array).filter(func(p): var e := Vector2(p).distance_to(c.at); return e > 1.9 and rooms._open(p, int(c.id), 0) and not rooms.used.has(p)); ts.sort_custom(func(a, b): return hash([c.id, a.x, a.y]) < hash([c.id, b.x, b.y]))
	var kinds: Array = ["gloom_slime", "ore_crawler"] if Dig.lv == 0 else [String(rooms.th.crawl[0]), String(rooms.th.foes[0])]; var at := []
	for p in ts:
		if at.size() >= 4: break
		if at.all(func(o): return Vector2(o).distance_to(Vector2(p)) >= 2.0): at.append(p)
	for k in at.size(): c.folk.append({"sp": kinds[0 if k < 3 else 1], "x": at[k].x, "y": at[k].y, "up": 0, "pack": int(c.id) * 10})

static func place(d: Dig, cave: int) -> Vector2i:
	## Where somebody's pack lies: in a cavern of no other note, not too near and not too far. (-1, -1): there is none like that.
	var from: Vector2 = d.gen.caves[cave - 1].at; var o: Array = d.gen.caves.filter(func(c): var e: float = (c.at as Vector2).distance_to(from); return int(c.id) != cave and String(c.kind) in ["cave", "den", "nest", "lode", "cache", "garden", "cavern", "mine", "geode"] and e > 15.0 and e < 80.0 and (c.tiles as Array).size() > 12)
	if o.is_empty(): return Vector2i(-1, -1)
	o.sort_custom(func(a, b): return (a.at as Vector2).distance_to(from) < (b.at as Vector2).distance_to(from)); var c: Dictionary = o[absi(hash([int(G.state.seed), cave, "pack"])) % mini(3, o.size())]
	var best := Vector2i(-1, -1); var low := 1e9
	for p in c.tiles:
		if DigGen.wet(int(d.gen.floor_[p.y * Dig.W + p.x])) or d.gen.cav[(p.y - 1) * Dig.W + p.x] != int(c.id): continue
		var s := Vector2(p).distance_to(c.at)
		for q in c.props: if Vector2(p).distance_to(Vector2(float(q[1]), float(q[2]))) < 1.8: s += 20.0
		for q in c.things: if Vector2(p).distance_to(Vector2(float(q.x), float(q.y))) < 1.8: s += 30.0
		if s < low: low = s; best = p
	return best
static func way_words(d: Dig, cave: int) -> Array:
	var v := Vector2(place(d, cave)) - (d.gen.caves[cave - 1].at as Vector2); return [int(roundf(v.length() / 5.0)) * 5, ["east", "southeast", "south", "southwest", "west", "northwest", "north", "northeast"][int(round(v.angle() / (PI / 4.0))) & 7]]
static func line(q: Dictionary, what: String) -> String: var l: Array = SAYS[kind(int(q.cave))][what]; return String(l[absi(hash([q.id, "says"])) % l.size()])

static func words(own: DigThings, q: Dictionary) -> String:
	## What the key would do now.
	var id := String(q.id); var nm := String(who(id)[0]); var k := kind(int(q.cave))
	if over(id): return "Talk to %s" % nm
	if k == "beasts": return "Talk to %s" % nm if done(own, q) else "Help %s" % nm
	if k == "ladder" and told(id): return "Fix %s's ladder  (%d wood)" % [short(id), WOOD] if G.have("wood") >= WOOD else "Talk to %s  (needs %d wood)" % [nm, WOOD]
	if k == "pack" and done(own, q): return "Give %s the pack" % short(id)
	return "Talk to %s" % nm
static func use(own: DigThings, q: Dictionary) -> void:
	var id := String(q.id); var g = q.get("man"); var nm := String(who(id)[0]); var k := kind(int(q.cave)); var st: Dictionary = Dig.st().took
	if not is_instance_valid(g): return
	if over(id): Speech.say(g, nm, ["I'm on my way up. Watch where you dig!", "See you upstairs!", "Thank you again!"][int(G.state.day) % 3]); return
	if done(own, q): _thank(own, q); return
	if k == "beasts": Speech.say(g, nm, line(q, "ask")); return
	if not told(id): st["h1:" + id] = 1; Sfx.play("ui_open", 0.4); Speech.say(g, nm, line(q, "ask") if k != "pack" else line(q, "ask") % way_words(own.d, int(q.cave))); G.changed.emit(); own.near(); return
	if k == "ladder" and G.have("wood") >= WOOD and G.pay({"wood": WOOD}, true):
		st["h2:" + id] = 1; Sfx.play("build", 0.9); Sfx.play("chop", 0.6); own.w.fx("dust", 4, g.position, 0, Color.WHITE, 14.0, 0.9); own.again("ladder:%d" % int(q.cave)); G.changed.emit(); _thank(own, q); return
	Speech.say(g, nm, line(q, "wait") if k != "pack" else line(q, "wait") % way_words(own.d, int(q.cave)))
static func _thank(own: DigThings, q: Dictionary) -> void:
	var id := String(q.id); var g: Node2D = q.man; var d := own.d; Dig.st().took[id] = 1; q["just"] = true; Sfx.play("reward", 0.8); G.teach(0.06); G.state.stats["rescued"] = int(G.state.stats.get("rescued", 0)) + 1
	own.w.drop_item("gold", q.pos + Vector2(0, 14), {"n": 40 + 45 * DigThemes.level(Dig.lv)}); for x in [6, -6]: own.w.drop_item("old_card", q.pos + Vector2(x, 14), {}, true)
	var found_ := 0
	for c in d.gen.caves:
		if found_ >= 4 or c.known or not (c.things as Array).any(func(th): return String(th.kind) == "chest"): continue
		if absi(hash([int(c.id), int(G.state.seed)])) % 3 == 0: Dig.st().get_or_add("hints", []).append(int(c.id)); found_ += 1
	Speech.say(g, String(who(id)[0]), line(q, "done")); var n := DigRescue.new(); n.own = own; n.q = q; n.g = g; g.add_child(n); G.changed.emit()
static func near(own: DigThings, q: Dictionary, e: float) -> void:
	## While you are about: what is written over them, the first call for help, and the pack that has to be found.
	var id := String(q.id)
	for th in own.w.town.things: if str(th.get("poi", "")) == "own:" + id: th["text"] = words(own, q)
	if over(id): return
	var k := kind(int(q.cave)); var g = q.get("man")
	if e < 210.0 and not q.has("called") and not told(id) and is_instance_valid(g) and own.d.gen.caves[int(q.cave) - 1].known: q["called"] = true; Speech.say(g, String(who(id)[0]), CALLS[k])
	if k == "pack" and told(id) and not done(own, q) and not own.list.any(func(o): return o.id == "pack:" + id):
		var at := place(own.d, int(q.cave)); if at.x >= 0: own.list.append({"id": "pack:" + id, "kind": "lostpack", "pos": Dig.p_of(at) + Vector2(0, 4), "tile": at, "t": {}, "cave": int(own.d.gen.cav[at.y * Dig.W + at.x]), "nodes": [], "of": id})
		else: Dig.st().took["h2:" + id] = 1
static func show_pack(own: DigThings, q: Dictionary) -> void:
	var s := Sprite2D.new(); s.texture = DB.atlas("dig/ladder", Rect2(104, 70, 26, 24)); s.centered = false; s.offset = Vector2(-13, -20); s.position = q.pos; own.w.ents.add_child(s); q.nodes.append(s)
	own._use(q, "Take %s's pack" % short(String(q.of)), func(): Dig.st().took["h2:" + String(q.of)] = 1; Sfx.play("grab", 0.9); own._hide(q); G.toast.emit("You have %s's pack. Bring it back." % short(String(q.of)), "bag"); G.changed.emit(), 26.0)

# ------------------------------------------------------------------ and up they go
var own: DigThings; var q := {}; var g: Sprite2D; var wait := 6.5; var foot := Vector2.INF; var up := 0.0
func _process(dt: float) -> void:
	if not is_instance_valid(g): return
	wait -= dt
	if wait > 0.0: return
	if foot == Vector2.INF:
		var l: Array = own.list.filter(func(o): return String(o.kind) == "ladder" and int(o.cave) == int(q.cave)); foot = (l[0].pos as Vector2) + Vector2(0, 2) if not l.is_empty() else g.position
		own.w.town.things = own.w.town.things.filter(func(th): return str(th.get("poi", "")) != "own:" + String(q.id)); own.w.solid[Dig.world_i(q.tile.x, q.tile.y)] &= ~2
	var to := foot - g.position
	if up <= 0.0 and to.length() > 1.5: var v := to.normalized() * minf(to.length(), 34.0 * dt); g.position += v; Looks.go(g, Looks.face(g, to), v.length()); return
	up += 30.0 * dt; g.flip_h = false; g.offset.y -= 30.0 * dt; Looks.go(g, 2, 24.0 * dt); g.modulate.a = clampf(1.0 - (up - 70.0) / 60.0, 0.0, 1.0)
	if up >= 130.0: q.erase("just"); own._hide(q)
