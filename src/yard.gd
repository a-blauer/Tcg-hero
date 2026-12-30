class_name Yard
extends Node
## The practice yard: the real game, in a fenced yard in the Greenmeadow, with every weapon, ability, talent and modifier to hand. It is what the browser
## build with the custom feature "yard" opens (main.gd), or --yard on the command line. A new game is begun that is never saved; only the Greenmeadow is
## dressed (ZonePlan.dress), so it opens quickly. On the right is the panel (YardPanel); the straw dummies are ordinary enemies with a habit of standing still
## (Straw), so a blow, a burn, a pull or a stun does to them just what it does to anyone.
const AT := Vector2i(-8, -60)          # the middle of the yard, in tiles from the middle of the Greenmeadow's heart
const HALF := Vector2i(17, 10)       # and how far it goes each way
const WIDE := 184.0                  # the panel's width on the 640 by 360 screen
## The dummies, in pixels from the middle: one by itself, a ring of five, four in a row for what goes through people, and one far off.
const DUMMIES := [[62, -6], [-150, -78], [-124, -98], [-122, -60], [-96, -84], [-168, -104], [-40, 104], [-10, 104], [20, 104], [50, 104], [226, -96]]
const BANDS := [["Satyrs", "foe_goblin", 4], ["Shamans", "foe_goblin_shaman", 2], ["Snappers", "foe_snapper", 3], ["Jackals", "foe_raider", 3], ["Bone Hounds", "foe_bonehound", 3], ["Ice Troll", "foe_troll", 1]]
var world: World
var hud: Hud
var p: Player
var panel: YardPanel
var mid := Vector2.ZERO
var straw: Array = []
var touch = null                     # the buttons for a touch screen, where there is one (YardTouch)
var endless_mana := false      # 1.13.1: mana and cooldowns are as they are in the game until you say otherwise: they looked free
var no_wait := false
var endless_health := true
var foe_level := 5
# what the meter has counted: since when, until when, how much, the last blow and the best
var from_t := 0.0; var last_t := -99.0; var total := 0.0; var last_hit := 0.0; var best := 0.0; var now_t := 0.0
var had := {}

# ------------------------------------------------------------------ the ground (World.generate)
static func spot(w: World) -> Vector2i: return Vector2i(w.centers["meadow"]) + AT
static func box(w: World) -> Rect2i: return Rect2i(spot(w) - HALF, HALF * 2 + Vector2i.ONE)
static func ground(w: World) -> void:
	var c := spot(w)
	w.plan_ell(c, HALF.x - 2.0, HALF.y - 1.5, "path"); w.plan_ell(c + Vector2i(-8, -5), 6.0, 3.8, "soil"); w.plan_ell(c + Vector2i(1, 6), 6.5, 2.0, "soil"); w.plan_ell(c + Vector2i(4, 0), 2.4, 1.7, "soil"); w.plan_ell(c + Vector2i(14, -6), 2.6, 1.9, "soil")
static func dress(w: World) -> void:
	## After everything else has been laid: the yard is swept, and its fence and its few things are put up.
	var r := box(w).grow(1); var wide := box(w).grow_individual(3, 2, 3, 7)      # (what is tall and stands below the fence would hide the yard)
	for i in w.placed.keys():
		var t := Vector2i(int(i) % World.N, int(i) / World.N)
		if not r.has_point(t) and not (wide.has_point(t) and int(DB.props[String(w.placed[i])].h) > 40): continue
		var ft = DB.props[String(w.placed[i])].get("foot"); w.placed.erase(i); w.solid_extra.erase(i)
		if ft is Array: for fy in int(ft[1]): for fx in range(-int(ft[0]), int(ft[0]) + 1): w.solid_extra.erase(int(i) - fy * World.N + fx)
	for y in range(r.position.y, r.end.y): for x in range(r.position.x, r.end.x): w.cleared[(y / 2) * World.N + x / 2] = true
	var c := spot(w); IslePlan.cur = "the yard"
	for x in range(-HALF.x, HALF.x + 1): IslePlan._put_at(w, "fence_meadow", c + Vector2i(x, -HALF.y), 2, true); IslePlan._put_at(w, "fence_meadow", c + Vector2i(x, HALF.y), 2, true)
	for y in range(-HALF.y + 1, HALF.y): IslePlan._put_at(w, "fencev_meadow", c + Vector2i(-HALF.x, y), 2, true); IslePlan._put_at(w, "fencev_meadow", c + Vector2i(HALF.x, y), 2, true)
	for q in [["rack_meadow", -3, -8], ["rack_meadow", 1, -8], ["banner_meadow", -6, -8], ["banner_meadow", 4, -8], ["hay_bale", 15, -8], ["hay_bale", 13, -8], ["hay_bale", -15, 7], ["hay_bale", -13, 8], ["barrel", 7, -8], ["crate", 9, -8], ["bench", -15, 1], ["torch", -15, -8], ["torch", 15, 8]]:
		IslePlan._put_at(w, String(q[0]), c + Vector2i(int(q[1]), int(q[2])), 2, true)

# ------------------------------------------------------------------ opening it
func begin(m: Node) -> void:
	world = m.world; hud = m.hud; p = world.player; mid = Vector2(spot(world)) * 16.0 + Vector2(8, 8)
	G.ask_class = false; var pl: Dictionary = G.state.player; pl.level = 60; pl["class"] = ""; pl["skills"] = {}; pl["bar"] = []; G.state.tips = []; G.settings["sharp"] = true
	for k in ["class", "move", "door"]: G.tips_seen().append(k)
	for b in DB.BIOMES: G.town(String(b)).found = true
	world.leave(); world.arrive("meadow"); p.position = mid + Vector2(-6, 34); world.spawn_t = 1e9; world.weather_t = 1e9; world.weather = "clear"
	for cc in world.creatures: if is_instance_valid(cc): cc.queue_free()
	world.creatures.clear(); world._limits(); world.cam.reset_smoothing(); world.bake_view()
	# the display keeps what a fight needs: the vitals, the abilities, the notices
	for c in [hud.top_right, hud.mini, hud.quest_panel, hud.pdock_box, hud.feed_box, hud.place_lbl, hud.place_sub, hud.toasts, hud.tip_box, hud.fed_icon, hud.food_bar]:
		c.modulate.a = 0.0; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.scale = Vector2.ZERO
	for k in hud.slots: (hud.slots[k][0] as Control).get_parent().visible = false      # (the belt: a weapon, potions and essence are nothing here)
	hud.set_process_unhandled_input(false); hud.set_process_unhandled_key_input(false)
	for a in ["interact", "work", "swap", "tools", "potion", "bag"]: InputMap.action_erase_events(a)
	panel = YardPanel.new(); panel.yard = self; hud.root.add_child(panel); touch = YardTouch.new(); touch.yard = self; hud.root.add_child(touch)
	for i in 6: learn(["firebolt", "nova", "spark", "slam", "whirl", "step"][i], 3); G.skill_bar()[i] = ["firebolt", "nova", "spark", "slam", "whirl", "step"][i]
	take("sword_3"); stand_up(); process_physics_priority = -5

func stand_up() -> void:
	## The dummies, new, each in its place.
	for c in straw: if is_instance_valid(c): world.creatures.erase(c); c.queue_free()
	straw.clear()
	for d in DUMMIES:
		var c: Creature = world.spawn_creature({"sp": "moss_wolf", "v": 0, "mods": [], "lvl": 20, "straw": true}, mid + Vector2(float(d[0]), float(d[1])))
		c.max_hp = 2000000.0; c.hp = c.max_hp; c.radius = 8.0; c.temper = "hostile"; c.is_foe = false; c.habit = Straw.stand(c); straw.append(c); had[c] = c.hp
func weaken() -> void:
	## The dummies at a fifth of their health, for what only works on the weak; "New dummies" makes them whole again.
	for c in straw: if is_instance_valid(c): c.hp = c.max_hp * 0.2; had[c] = c.hp; c.set_meta("weak", true)
func send(k: int) -> void:
	## Some real enemies, round the far side of the yard. They leave nothing when they fall.
	var b: Array = BANDS[k]
	for i in int(b[2]):
		var inst := G.make_inst(String(b[1]), foe_level, 1.0); inst.v = 0; inst.mods = []; inst["risen"] = true
		var c := world.spawn_creature(inst, world._free_near(mid + Vector2(90 + 26 * (i % 2), -40 + 34 * i))); c.aggro = true; c.temper = "hostile"; had[c] = c.hp
func spar() -> void:
	## Someone to block and parry: a satyr who keeps coming, hits like a feather and never goes down.
	var inst := G.make_inst("foe_goblin", 5, 1.0); inst.v = 0; inst.mods = []; inst["risen"] = true
	var c := world.spawn_creature(inst, world._free_near(mid + Vector2(70, 10))); c.aggro = true; c.temper = "hostile"; c.max_hp = 2000000.0; c.hp = c.max_hp; c.atk = 0.5; c.radius = 7.0; had[c] = c.hp; c.set_meta("weak", true)
func clear_foes() -> void:
	for c in world.creatures.duplicate(): if is_instance_valid(c) and not straw.has(c): world.creatures.erase(c); c.queue_free()
	for n in world.ents.get_children(): if n is Projectile or n is HeroShot or n is HeroPatch: n.queue_free()

# ------------------------------------------------------------------ what is in hand, and what you know
func in_hand() -> String:
	var z: String = G.zw_hand()
	if z != "": return z
	var ty := String(G.state.player.weapon); return "%s_%d" % [ty, G.wgrade(ty)]
func take(id: String) -> void:
	if ":" in id: G.state.player["zw"] = [id]; G.state.player.erase("stored"); G.take_zw(id)
	else: G.add_weapon(id.split("_")[0], int(id.split("_")[1])); G.take_up(id.split("_")[0], int(id.split("_")[1]))
	if p.state in [Player.ATTACK, Player.GUARD, Player.CHARGE, Player.STANCE]: p.state = Player.MOVE
	p.arms.reset(); p.refresh_weapon(); p.reload = 0.0; p.ammo = p.arms.full_ammo(); reset_meter()
func learn(id: String, rank: int) -> void:
	if rank <= 0: G.state.player.skills.erase(id)
	else: G.state.player.skills[id] = rank
	G.recalc(); G.changed.emit()
func wear(powers: Dictionary) -> void:
	## powers: key -> how many pieces carry it (1 or 2). They go on the helm, the armor, the gloves and the boots, in that order.
	var slots := ["head", "body", "hands", "feet"]; var i := 0; G.state.player["gear"] = []; G.state.player["equip"] = {}
	for k in powers:
		for n in int(powers[k]):
			if i >= 4: break
			var id := Mods.write("%s_100" % slots[i], 0, [String(k)]); G.state.player.gear.append(id); G.state.player.equip[slots[i]] = id; i += 1
	G.recalc(); p._wear(); G.changed.emit()

func reset_meter() -> void: total = 0.0; last_hit = 0.0; best = 0.0; from_t = now_t; last_t = -99.0
func a_second() -> float: return total / maxf(1.0, last_t - from_t) if total > 0.0 else 0.0

func _physics_process(dt: float) -> void:
	if p == null: return
	now_t += dt; G.state.time = DB.DAY_LEN * 0.42; world.spawn_t = 1e9; world.weather_t = 1e9; G.state.player["food"] = 0.0
	if endless_mana: p.mana = G.max_mana()
	if no_wait: p.skill_cd.clear(); p.sp_cds.clear()
	if endless_health or p.hp < G.max_hp() * 0.12:
		if not endless_health and not p.dead: world.number(p.position, "Knocked out! Healed.", Color("ffd070"))
		p.hp = maxf(p.hp, G.max_hp())
	if p.dead: p.dead = false; p.state = Player.MOVE; p.hp = G.max_hp(); hud.death.visible = false
	var r := Rect2(mid - Vector2(HALF) * 16.0, Vector2(HALF) * 32.0).grow_individual(-12, -8, -12, -10)
	p.position = p.position.clamp(r.position, r.end)
	p.hands_off = panel.over()
	# the meter: what everyone in the yard has lost since the last tick
	var hit := 0.0
	for c in world.creatures:
		if not is_instance_valid(c): continue
		var was: float = had.get(c, c.max_hp)
		if c.hp < was: hit += was - maxf(c.hp, 0.0)
		had[c] = c.hp
	if hit > 0.0:
		if now_t - last_t > 3.0: total = 0.0; best = 0.0; from_t = now_t
		total += hit; last_hit = hit; best = maxf(best, hit); last_t = now_t
	elif now_t - last_t > 3.0:
		for c in straw: if is_instance_valid(c) and c.hp < c.max_hp and not c.has_meta("weak"): c.hp = c.max_hp; had[c] = c.hp

func _process(_dt: float) -> void:
	if world == null or panel == null or not panel.visible: return
	G.set_meta("aim", not panel.over()); hud.dock_box.position.x = -WIDE * 0.5 if panel.open else 0.0; hud.boss_box.visible = false
	if panel.open: world.cam.offset += Vector2(WIDE * 0.5, 0.0) / world.cam.zoom.x


class Straw extends FoeHabit:
	## A dummy: it stands where it was put, and shows what is done to it.
	var home := Vector2.ZERO
	var post: Sprite2D
	var lean := 0.0
	var was := 0.0
	static func stand(who: Creature) -> Straw:
		var h := Straw.new(); h.c = who; h.kind = ""; h.home = who.position; h.was = who.hp; who.spr.visible = false; h.post = Sprite2D.new(); h.post.texture = DB.prop_tex("dummy"); h.post.offset = Vector2(0, -h.post.texture.get_height() / 2.0 + 3.0); who.add_child(h.post); return h
	func tick(dt: float, _pl, _to: Vector2, _d: float) -> bool:
		if c.kv.length() > 8.0: lean = clampf(lean + c.kv.x * dt * 0.05, -0.5, 0.5) if absf(c.kv.x) > 10.0 else lean + (0.02 if randf() < 0.5 else -0.02)
		elif c.hp < was: lean += 0.12 * c.recoil_dir
		was = c.hp; c.kv = c.kv.lerp(Vector2.ZERO, 1.0 - exp(-dt * 7.0)); lean = lerpf(lean, sin(c.anim * 26.0) * absf(lean) * 0.5, 1.0 - exp(-dt * 7.0))
		c.position = c.position.lerp(home, 1.0 - exp(-dt * 5.0)) if c.pull_t <= 0.0 else c.position      # (what is pulled comes along, then goes back to its place)
		c.state = Creature.S_IDLE; c.aggro = true; c.winded = 0.0; c.show_bar = 0.0; c.spr.visible = false
		post.rotation = lean; post.modulate = Color(3, 3, 3) if c.flash > 0.0 else (Color(0.7, 0.88, 1.3) if c.chill > 0.0 or c.root > 0.0 else Color.WHITE); c.queue_redraw()
		return true
	func struck(_knock: Vector2, _crit: bool) -> float: return 1.0
	func pile() -> bool: return false
	func dying() -> bool: c.hp = c.max_hp; return true
	func died() -> void: pass
