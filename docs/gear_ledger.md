# The gear ledger

Written by `tests/balance.gd`; do not edit by hand. Worth is a piece's stats counted in points of health (`GearBudget.WORTH`). The rules are at the top of `src/gear_budget.gd`.

## Crafted

| Slot | Grade | Name | Stats | Worth | Gold |
|---|---|---|---|---|---|
| head | 1 | Leather Cap | { "hp": 6.0, "crit": 1.0 } | 8 | 0 |
| head | 2 | Iron Helm | { "hp": 12.0, "crit": 2.0 } | 16 | 150 |
| head | 3 | Steel Helm | { "hp": 18.0, "crit": 3.0 } | 24 | 500 |
| head | 4 | Mithril Circlet | { "hp": 24.0, "crit": 4.0 } | 32 | 1500 |
| head | 5 | Adamant Helm | { "hp": 30.0, "crit": 5.0 } | 40 | 4000 |
| head | 6 | Starglass Crown | { "hp": 36.0, "crit": 6.0 } | 48 | 9000 |
| body | 1 | Leather Jerkin | { "hp": 14.0, "def": 2.0 } | 19 | 0 |
| body | 2 | Iron Cuirass | { "hp": 28.0, "def": 4.0 } | 38 | 240 |
| body | 3 | Steel Cuirass | { "hp": 42.0, "def": 6.0 } | 57 | 800 |
| body | 4 | Mithril Mail | { "hp": 56.0, "def": 8.0 } | 76 | 2400 |
| body | 5 | Adamant Plate | { "hp": 70.0, "def": 10.0 } | 95 | 6400 |
| body | 6 | Starglass Plate | { "hp": 84.0, "def": 12.0 } | 114 | 14400 |
| hands | 1 | Leather Gloves | { "atk": 4.0, "crit": 1.0 } | 12 | 0 |
| hands | 2 | Iron Gauntlets | { "atk": 8.0, "crit": 2.0 } | 24 | 120 |
| hands | 3 | Steel Gauntlets | { "atk": 12.0, "crit": 3.0 } | 36 | 400 |
| hands | 4 | Mithril Grips | { "atk": 16.0, "crit": 4.0 } | 48 | 1200 |
| hands | 5 | Adamant Gauntlets | { "atk": 20.0, "crit": 5.0 } | 60 | 3200 |
| hands | 6 | Starglass Gauntlets | { "atk": 24.0, "crit": 6.0 } | 72 | 7200 |
| feet | 1 | Leather Boots | { "speed": 1.5, "hp": 5.0 } | 9 | 0 |
| feet | 2 | Iron Greaves | { "speed": 3.0, "hp": 10.0 } | 18 | 120 |
| feet | 3 | Steel Greaves | { "speed": 4.5, "hp": 15.0 } | 26 | 400 |
| feet | 4 | Mithril Treads | { "speed": 6.0, "hp": 20.0 } | 35 | 1200 |
| feet | 5 | Adamant Greaves | { "speed": 7.5, "hp": 25.0 } | 44 | 3200 |
| feet | 6 | Starglass Greaves | { "speed": 9.0, "hp": 30.0 } | 52 | 7200 |
| charm | 1 | Clover Charm | { "mana": 16.0 } | 8 | 0 |
| charm | 2 | Iron Token | { "def": 6.0 } | 15 | 150 |
| charm | 3 | Steel Signet | { "gold": 12.0 } | 24 | 500 |
| charm | 4 | Mithril Lens | { "crit": 8.0, "mana": 30.0 } | 31 | 1500 |
| charm | 5 | Adamant Locket | { "essence": 10.0, "hp": 25.0 } | 40 | 4000 |
| charm | 6 | Star Compass | { "atk": 10.0, "speed": 6.0, "essence": 8.0 } | 52 | 9000 |

## From the zones

| Zone | Grade | Piece | Stats | Worth | Crafted beside it |
|---|---|---|---|---|---|
| meadow | 1.0 | Meadowguard Helm | { "hp": 8.0, "def": 1.0 } | 10 | 8 |
| meadow | 1.0 | Meadowguard Plate | { "hp": 17.0, "def": 2.0 } | 22 | 19 |
| meadow | 1.0 | Meadowguard Gauntlets | { "atk": 3.0, "hp": 4.0 } | 12 | 12 |
| meadow | 1.0 | Meadowguard Greaves | { "hp": 8.0, "speed": 1.0 } | 10 | 9 |
| meadow | 1.0 | Wildflower Hood | { "hp": 5.0, "crit": 2.0 } | 9 | 8 |
| meadow | 1.0 | Wildflower Tunic | { "hp": 12.0, "crit": 2.0, "speed": 2.0 } | 21 | 19 |
| meadow | 1.0 | Wildflower Gloves | { "atk": 4.0, "crit": 2.0 } | 14 | 12 |
| meadow | 1.0 | Wildflower Boots | { "speed": 2.0, "hp": 4.0 } | 9 | 9 |
| forest | 1.5 | Thornbark Helm | { "hp": 12.0, "def": 1.0 } | 14 | 12 |
| forest | 1.5 | Thornbark Plate | { "hp": 25.0, "def": 4.0 } | 35 | 28 |
| forest | 1.5 | Thornbark Gauntlets | { "atk": 5.0, "hp": 7.0 } | 20 | 18 |
| forest | 1.5 | Thornbark Greaves | { "hp": 12.0, "speed": 2.0 } | 17 | 13 |
| forest | 1.5 | Mosswalker Hood | { "hp": 7.0, "crit": 3.0 } | 13 | 12 |
| forest | 1.5 | Mosswalker Tunic | { "hp": 18.0, "crit": 3.0, "speed": 2.0 } | 29 | 28 |
| forest | 1.5 | Mosswalker Gloves | { "atk": 7.0, "crit": 2.0 } | 22 | 18 |
| forest | 1.5 | Mosswalker Boots | { "speed": 4.0, "hp": 6.0 } | 16 | 13 |
| autumn | 2.0 | Harvest Helm | { "hp": 15.0, "def": 1.0 } | 18 | 16 |
| autumn | 2.0 | Harvest Plate | { "hp": 33.0, "def": 5.0 } | 46 | 38 |
| autumn | 2.0 | Harvest Gauntlets | { "atk": 7.0, "hp": 9.0 } | 26 | 24 |
| autumn | 2.0 | Harvest Greaves | { "hp": 15.0, "speed": 2.0 } | 20 | 18 |
| autumn | 2.0 | Scarecrow Hood | { "hp": 10.0, "crit": 4.0 } | 18 | 16 |
| autumn | 2.0 | Scarecrow Tunic | { "hp": 24.0, "crit": 4.0, "speed": 3.0 } | 40 | 38 |
| autumn | 2.0 | Scarecrow Gloves | { "atk": 9.0, "crit": 3.0 } | 28 | 24 |
| autumn | 2.0 | Scarecrow Boots | { "speed": 5.0, "hp": 8.0 } | 20 | 18 |
| coast | 2.5 | Tideguard Helm | { "hp": 19.0, "def": 1.0 } | 22 | 20 |
| coast | 2.5 | Tideguard Plate | { "hp": 41.0, "def": 6.0 } | 56 | 48 |
| coast | 2.5 | Tideguard Gauntlets | { "atk": 8.0, "hp": 11.0 } | 31 | 30 |
| coast | 2.5 | Tideguard Greaves | { "hp": 19.0, "speed": 3.0 } | 26 | 22 |
| coast | 2.5 | Driftweave Hood | { "hp": 12.0, "crit": 4.0 } | 20 | 20 |
| coast | 2.5 | Driftweave Tunic | { "hp": 30.0, "crit": 4.0, "speed": 4.0 } | 48 | 48 |
| coast | 2.5 | Driftweave Gloves | { "atk": 11.0, "crit": 4.0 } | 36 | 30 |
| coast | 2.5 | Driftweave Boots | { "speed": 6.0, "hp": 10.0 } | 25 | 22 |
| swamp | 3.0 | Bogiron Helm | { "hp": 23.0, "def": 2.0 } | 28 | 24 |
| swamp | 3.0 | Bogiron Plate | { "hp": 50.0, "def": 7.0 } | 68 | 57 |
| swamp | 3.0 | Bogiron Gauntlets | { "atk": 10.0, "hp": 13.0 } | 38 | 36 |
| swamp | 3.0 | Bogiron Greaves | { "hp": 23.0, "speed": 3.0 } | 30 | 26 |
| swamp | 3.0 | Mirefoot Hood | { "hp": 15.0, "crit": 5.0 } | 25 | 24 |
| swamp | 3.0 | Mirefoot Tunic | { "hp": 36.0, "crit": 5.0, "speed": 5.0 } | 58 | 57 |
| swamp | 3.0 | Mirefoot Gloves | { "atk": 13.0, "crit": 5.0 } | 42 | 36 |
| swamp | 3.0 | Mirefoot Boots | { "speed": 7.0, "hp": 12.0 } | 30 | 26 |
| fungal | 3.4 | Sporeshell Helm | { "hp": 26.0, "def": 2.0 } | 31 | 27 |
| fungal | 3.4 | Sporeshell Plate | { "hp": 56.0, "def": 8.0 } | 76 | 65 |
| fungal | 3.4 | Sporeshell Gauntlets | { "atk": 11.0, "hp": 15.0 } | 42 | 41 |
| fungal | 3.4 | Sporeshell Greaves | { "hp": 26.0, "speed": 4.0 } | 36 | 30 |
| fungal | 3.4 | Glowcap Hood | { "hp": 17.0, "crit": 6.0 } | 29 | 27 |
| fungal | 3.4 | Glowcap Tunic | { "hp": 41.0, "crit": 6.0, "speed": 5.0 } | 66 | 65 |
| fungal | 3.4 | Glowcap Gloves | { "atk": 15.0, "crit": 5.0 } | 48 | 41 |
| fungal | 3.4 | Glowcap Boots | { "speed": 8.0, "hp": 13.0 } | 33 | 30 |
| steppe | 3.8 | Windrider Helm | { "hp": 29.0, "def": 2.0 } | 34 | 30 |
| steppe | 3.8 | Windrider Plate | { "hp": 63.0, "def": 9.0 } | 86 | 72 |
| steppe | 3.8 | Windrider Gauntlets | { "atk": 13.0, "hp": 17.0 } | 50 | 46 |
| steppe | 3.8 | Windrider Greaves | { "hp": 29.0, "speed": 4.0 } | 39 | 33 |
| steppe | 3.8 | Nomad Hood | { "hp": 19.0, "crit": 7.0 } | 33 | 30 |
| steppe | 3.8 | Nomad Tunic | { "hp": 46.0, "crit": 7.0, "speed": 6.0 } | 75 | 72 |
| steppe | 3.8 | Nomad Gloves | { "atk": 17.0, "crit": 6.0 } | 54 | 46 |
| steppe | 3.8 | Nomad Boots | { "speed": 9.0, "hp": 15.0 } | 38 | 33 |
| desert | 4.2 | Sunforged Helm | { "hp": 32.0, "def": 2.0 } | 37 | 34 |
| desert | 4.2 | Sunforged Plate | { "hp": 69.0, "def": 10.0 } | 94 | 80 |
| desert | 4.2 | Sunforged Gauntlets | { "atk": 14.0, "hp": 18.0 } | 53 | 50 |
| desert | 4.2 | Sunforged Greaves | { "hp": 32.0, "speed": 5.0 } | 44 | 37 |
| desert | 4.2 | Dunecloak Hood | { "hp": 21.0, "crit": 7.0 } | 35 | 34 |
| desert | 4.2 | Dunecloak Tunic | { "hp": 51.0, "crit": 7.0, "speed": 6.0 } | 80 | 80 |
| desert | 4.2 | Dunecloak Gloves | { "atk": 18.0, "crit": 6.0 } | 57 | 50 |
| desert | 4.2 | Dunecloak Boots | { "speed": 10.0, "hp": 16.0 } | 41 | 37 |
| barrens | 4.6 | Bonewall Helm | { "hp": 35.0, "def": 3.0 } | 42 | 37 |
| barrens | 4.6 | Bonewall Plate | { "hp": 76.0, "def": 11.0 } | 104 | 87 |
| barrens | 4.6 | Bonewall Gauntlets | { "atk": 15.0, "hp": 20.0 } | 58 | 55 |
| barrens | 4.6 | Bonewall Greaves | { "hp": 35.0, "speed": 5.0 } | 48 | 40 |
| barrens | 4.6 | Dustwalker Hood | { "hp": 23.0, "crit": 8.0 } | 39 | 37 |
| barrens | 4.6 | Dustwalker Tunic | { "hp": 56.0, "crit": 8.0, "speed": 7.0 } | 90 | 87 |
| barrens | 4.6 | Dustwalker Gloves | { "atk": 20.0, "crit": 7.0 } | 64 | 55 |
| barrens | 4.6 | Dustwalker Boots | { "speed": 11.0, "hp": 18.0 } | 46 | 40 |
| volcanic | 5.0 | Emberplate Helm | { "hp": 39.0, "def": 3.0 } | 46 | 40 |
| volcanic | 5.0 | Emberplate Plate | { "hp": 83.0, "def": 12.0 } | 113 | 95 |
| volcanic | 5.0 | Emberplate Gauntlets | { "atk": 17.0, "hp": 22.0 } | 64 | 60 |
| volcanic | 5.0 | Emberplate Greaves | { "hp": 39.0, "speed": 6.0 } | 54 | 44 |
| volcanic | 5.0 | Cinderwrap Hood | { "hp": 25.0, "crit": 9.0 } | 43 | 40 |
| volcanic | 5.0 | Cinderwrap Tunic | { "hp": 61.0, "crit": 9.0, "speed": 8.0 } | 99 | 95 |
| volcanic | 5.0 | Cinderwrap Gloves | { "atk": 22.0, "crit": 8.0 } | 71 | 60 |
| volcanic | 5.0 | Cinderwrap Boots | { "speed": 12.0, "hp": 19.0 } | 49 | 44 |
| crystal | 5.5 | Prismguard Helm | { "hp": 42.0, "def": 3.0 } | 50 | 44 |
| crystal | 5.5 | Prismguard Plate | { "hp": 91.0, "def": 13.0 } | 124 | 104 |
| crystal | 5.5 | Prismguard Gauntlets | { "atk": 18.0, "hp": 24.0 } | 69 | 66 |
| crystal | 5.5 | Prismguard Greaves | { "hp": 42.0, "speed": 6.0 } | 57 | 48 |
| crystal | 5.5 | Glimmerweave Hood | { "hp": 27.0, "crit": 10.0 } | 47 | 44 |
| crystal | 5.5 | Glimmerweave Tunic | { "hp": 67.0, "crit": 10.0, "speed": 8.0 } | 107 | 104 |
| crystal | 5.5 | Glimmerweave Gloves | { "atk": 24.0, "crit": 8.0 } | 76 | 66 |
| crystal | 5.5 | Glimmerweave Boots | { "speed": 13.0, "hp": 21.0 } | 54 | 48 |
| tundra | 6.0 | Frostbound Helm | { "hp": 46.0, "def": 3.0 } | 54 | 48 |
| tundra | 6.0 | Frostbound Plate | { "hp": 99.0, "def": 15.0 } | 136 | 114 |
| tundra | 6.0 | Frostbound Gauntlets | { "atk": 20.0, "hp": 26.0 } | 76 | 72 |
| tundra | 6.0 | Frostbound Greaves | { "hp": 46.0, "speed": 7.0 } | 64 | 52 |
| tundra | 6.0 | Snowstalker Hood | { "hp": 30.0, "crit": 11.0 } | 52 | 48 |
| tundra | 6.0 | Snowstalker Tunic | { "hp": 73.0, "crit": 11.0, "speed": 9.0 } | 118 | 114 |
| tundra | 6.0 | Snowstalker Gloves | { "atk": 26.0, "crit": 9.0 } | 83 | 72 |
| tundra | 6.0 | Snowstalker Boots | { "speed": 15.0, "hp": 23.0 } | 60 | 52 |

## Problems

None.
