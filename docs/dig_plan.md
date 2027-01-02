# The ground under the shop: what it is and why

He asked for it on 2026-12-29 ("Build it all the way out until its complete... above and beyond"), and went to bed. Everything below was decided by me
from his own notes; he said yes to the outline. On 2026-12-30 he made it the game ("I'd like to make the pivot to the digging version of our game officially."): it is TCG Hero 2.0.0. Newest state of the work is at the bottom.

## What it is
- The shop and the town stay. The zones, the gate north and the blimps are gone: everything else lies under the shop.
- **Twelve layers**, one for the theme of each old zone, in the same order (`DB.ZONE_ORDER`), and a last small one under them. Each is a map of its own, 384 x 336 tiles,
  worked out from the save's seed (`DigGen.make(seed, layer)`), and nothing in it grows back. Layer 0 is the one from tests 1 to 3 and must come out exactly the same (old saves).
- Down one layer: beat its **lord** (behind a locked gate; the key is in the camps' chests) and win the next **travel tool** at the Gilded Hand (`ToolDuel`, `Travel`). Then the
  **lift** in the basement goes there. Every layer has a landing in the middle: lift, stock hatch, light.
- Each layer has three bosses (the 36 of `BossBook`): the chief in his great camp, the great beast in its lair, the lord in the brick chamber.
- **Each layer has one danger, and the travel tool that lets you in is what helps against it:**
  1 Topsoil none | 2 Rootwood: brambles that creep into dark tunnels from their hearts (Bramble Shears) | 3 Amber Barrows: wasp nests in the walls (Wasp Smoker) |
  4 Drowned Shore: water bursts in; rivers to bridge (Rope Bridge) | 5 Black Fen: deep mud, marsh gas that torches light (Mud Shoes) | 6 Glowcap Deep: spore clouds, air runs out (Spore Mask) |
  7 Broken Steppe: chasms, falling rocks (Climbing Rig) | 8 Buried City: sand pours in, beams hold it (Storm Goggles) | 9 Bone Fields: ghosts come out of the dark, light keeps them off (Spirit Lantern) |
  10 Fire Below: lava runs in (Cooling Charge) | 11 Crystal Halls: lightning between crystals (Lightning Rod) | 12 Frozen Deep: cold, ice (Fur Coat)
- **Digging gets quicker:** five grades of tools, lanterns, blast kegs, the digging machine, drills for the deep lodes, a harvester for the garden, stock hatches below.
- **Building:** lights, floors, walls, beams, bridges, decorations, garden beds with more crops (and trees for wood).
- **Where enemies live** (2.4.0): in each layer a town, a fort, temple or tomb, a place where they work, three outposts and three camps, built from `data/sites.json` (`DigSites`): streets, rooms, gates, patrols, a leader with a big chest, goods to break open.
- To find: camps, chests, secrets, damaged cards, the hand-made places of the old zones (`data/scenes`), a trader, card players by their fires, lost miners, geodes, vaults.
- Rules he gave: nothing respawns; big layers; first caverns gentle (1 to 3 in them); resources not too many; what lies in the rock is set into it; dug width is the hero's width; R changes tools and weapon;
  damaged cards hide what they are until their dirt is wiped off (they lie face up under it: `src/crust.gd`, `WorkRestore`; which card it is, is settled when it first comes onto the bench, `Foil.next_old`, so starting over never makes it a better one); packs from the tavern (Fair and up) and the rival's shop; the farm gives basic ink and paper, special materials come from digging; Common and Uncommon essence in the ground, rarer from camps, chests, bosses.

## Files
`src/dig.gd` (the ground while it is dug, layers, saving), `dig_gen.gd` (how a layer lies), `dig_themes.gd` (everything that differs from layer to layer), `dig_rooms.gd` (what stands in each cavern),
`dig_life.gd` (who lives there, chests, bosses), `dig_danger.gd` (the dangers), `dig_build.gd` (building), `dig_machines.gd`, `dig_lift.gd` (the lift and its window), `dig_map.gd`.
Art: `art_src/art500_dig.py` (test 1 to 3), `art_src/art510_layers.py` (rock and floors of every layer).
A layer's state is `Dig.st()` (`G.state.dig` for layer 0, `G.state.dig.layers["n"]` for the rest).

## State of the work
**2026-12-30, the full version ("dig 4"):** all twelve layers and the bottom are in, each with its rock, floors, light, air, two tunes, folk, plants, danger, camps, scenes, three bosses, and a note from
your grandmother at the landing. The Hollow King is the last boss. Checked:
- Every boss was fought by the test player on its own ground (tests/boss_bot.gd): 68 to 232 seconds each; the King 229.
- What a whole layer holds was counted: essence 64 to 106, iron ore 210 to 265 in the first three layers, 60 to 80 after that, mithril 210 to 340 (layers 7 to 9), adamant 175 to 240 (10 to 12), what glows 30 to 70 a layer
  (a tile gives two or three); a deep lode holds 160 to 250. The Grand Hall takes 20 or so of each crop, and every crop can be grown from seed.
- All 34 goals tick off when the thing is done (they have texts of 90 letters or less).
- Two games digging together, in one layer and in two (`--nethost --dig`, `--netjoin --dig`), and the older test of playing together.
- A save opens in a third of the time: only the land by the town is laid out above ground.
- The exported build was played with a real pointer and keys, alone and two together over the network by the code.
Added on top of the plan: lanterns in five grades, rails and mine carts, seven more crops, daily goals and milestones for digging, playing together, and one great picture of the ground cut open, which
the title, the opening, the endings and the lift are shown on.

Last polish: doors and stairs fade, the light runs into a cavern as its wall gives way, bosses stand out from their floors, Back to the lift on the map, a short film (dev_tools/film.gd).

**Not wanted now:** story. **Waiting:** the look of the bosses, until he has played them.
**Ideas not built:** fishing in the ponds, a second stop of the lift far out in a layer, weather in the great caverns.
