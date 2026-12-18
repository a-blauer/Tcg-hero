class_name LightSpot
extends PointLight2D
## 0.92.0: one light in the world. Lighting paints every LightSpot into its light map (a small picture of how much light falls on
## each part of the screen, multiplied over the world) and, if the light glows, lays a soft halo over whatever gives it off.
## Godot's own 2D light pipeline never draws it (enabled stays false): in the Compatibility renderer a sprite can take at most
## 15 lights, and a street of lamps and lit windows needs more than that; the light map has no such limit and cannot overexpose.
## It is still a PointLight2D, so older code can keep setting color, energy and texture_scale (reach = 128 px x texture_scale).
## Make one with Lighting.spot(parent, kind, at) - the kinds are in Lighting.KINDS - or set the fields below by hand.

var kind := ""                 # the preset it was made from ("" for a light set up by hand)
var flicker := 0.0             # how much it wavers: 0 steady, 1 a guttering torch
var pulse := 0.0               # a slow breathing: 0 none, 1 strong (crystals, auras)
var glow := 0.0                # the halo laid over the source, radius in pixels (0: none)
var glow_a := 0.0              # how strong the halo is at its middle
var day := 0.0                 # how much of the halo still shows in full daylight (a hearth, a crystal), 0..1
var tint := -1.0               # how strong the warm wash of its own colour is at its middle after dark (Lighting KINDS "tint"); -1: Lighting decides by its group
var mul := -1.0                # 0.92.0 round 2: how much it lifts the light map (Lighting KINDS "mul"); -1: Lighting decides by its group
var core := false              # 0.92.0 round 2: a small pool with a bright middle (a street lamp), not the broad soft one
var shape := ""                # "" a round pool; "spill" a soft rectangle, wider than deep (the light from a row of windows on the ground)
var drop := 0.0                # how far below the light's own place its pool lies on the ground, in pixels (a window's spill lies in front of the wall)
var glow_up := 0.0             # how far above the pool the halo sits, in pixels (a street lamp's head, over the pool round its foot)
var seed := 0.0

func _init() -> void:
	enabled = false; seed = randf() * 100.0; add_to_group("light_spot")

func reach() -> float:
	## How far the light falls, in pixels from its middle.
	return 128.0 * texture_scale
