class_name Decoy
extends Node2D
## 1.9.0: the scarecrow a Scarecrow set leaves behind (Knacks, Straw Double). Enemies near it go for it and not for you. It has what an enemy looks for in whoever it is
## after (as Player and RemotePlayer have), and takes their blows without minding. Bosses are not fooled. When it goes it may go up in flame.
const ATTACK := Player.ATTACK
const DASH := Player.DASH
var world
var dead := false; var state := 0; var tool := ""; var aim := Vector2.RIGHT; var vel := Vector2.ZERO; var velocity := Vector2.ZERO; var knock := Vector2.ZERO; var iframes := 0.0; var hp := 1.0; var channel_t := 0.0; var snare_t := 0.0; var chill_t := 0.0
var t := 0.0; var life := 2.0; var flare := 0.0; var mine := true; var shudder := 0.0
var spr: Sprite2D

static func stand(w, at: Vector2, secs: float, burst: float) -> void:
	Net.show("decoy", at, [secs, burst > 0.0]); _put(w, at, secs, burst, true); w.puff(at + Vector2(0, -8), 8, Color("e0c070"), 14.0, 0.4); Sfx.play("rustle", 0.6)
static func _put(w, at: Vector2, secs: float, burst: float, mine_: bool) -> void: var d := Decoy.new(); d.world = w; d.position = at; d.life = secs; d.flare = burst; d.mine = mine_; w.ents.add_child(d); w.decoys.append(d)
func _ready() -> void:
	spr = Sprite2D.new(); spr.texture = DB.prop_tex("scarecrow_post"); spr.offset = Vector2(0, -spr.texture.get_height() / 2.0 + 3.0); add_child(spr)
func take_hit(_dmg: float, from: Vector2, _s = null, _st := {}) -> bool: shudder = 0.25; Sfx.src = position; Sfx.play("rustle", 0.5, 0.2); Sfx.src = Vector2.INF; var _f := from; return false
func afflict(_s: Dictionary, _f: Vector2) -> void: pass
func _process(dt: float) -> void:
	if world == null or world.freeze > 0.0 or (world.hud != null and world.hud.window_open() and not Net.on): return
	t += dt; shudder = maxf(0.0, shudder - dt); spr.position.x = (1.0 if int(t * 30.0) % 2 == 0 else -1.0) if shudder > 0.0 or t > life - 0.4 else 0.0
	if t < life: return
	dead = true; world.decoys.erase(self)
	if flare != 0.0:
		Net.hushed += 1; FxSheet.blast(world, position, 40.0, "fire"); Sfx.src = position; Sfx.play("boom", 0.6); Sfx.src = Vector2.INF; Net.hushed -= 1
		if mine: for c in world.creatures.duplicate(): if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(position) < c.radius + 44.0: c.take_hit(flare, (c.position - position).normalized() * 120.0, false, "fire")
	else: Net.hushed += 1; world.puff(position + Vector2(0, -8), 8, Color("e0c070"), 14.0, 0.4); Net.hushed -= 1
	queue_free()
