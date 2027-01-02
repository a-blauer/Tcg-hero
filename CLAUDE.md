# TCG Hero

A pixel-art game in Godot 4.6.1 (GDScript): you run a trading-card shop in the town of Inkhaven, dig under it for what cards are made of (twelve layers and a bottom), fight what lives there, and play the card game. Up to eight can play together. Since 2.0.0 this is the game; the version with the open land north of town is the branch `outdoor`.

- `docs/dig_plan.md`: the ground under the shop, what it is and why. `docs/notes_1x.md`: how every other part works, by release, newest first: **grep it for the class or subject before changing something**. `docs/card_rules.md`: rules for cards. `README.md`: for players, with the change log.

## Layout
- `src/` scripts, `data/` JSON tables, `assets/` art and audio, `art_src/` the Python that makes both, `tests/smoke.gd` the checks, `tests/peek.gd` pictures, `dev_tools/` everything else.
- All tuning data is in `src/db.gd`. Art and sound are never edited by hand: change the script in `art_src/` and rerun it. Machines and creatures are built as solid models (`art400_clay.py`, `art570_rigs.py`), never from flat rectangles.

## Running (headless Linux)
- `godot --headless --path . --import` after any change of art or sound. `dev_tools/parse_check.sh` first: a parse error makes the harness hang until its timeout (`tests/peek.gd` is not covered: run it once and look for "Parse Error").
- Tests: `dev_tools/tests.py` (set `GODOT`). `changed` (what the diff touches), `fast` (5 min), `full` (15 min, before a release), `run _a,_b`. Every run must end `SMOKE DONE, failures: 0`. A group passes on its own; wait with `wait()` and `until()`, never a timer.
- Pictures: `PEEK_DIR=/tmp/x xvfb-run ... godot --path . -- --peek --only=ext --file=/tmp/x.gd`, a script `extends RefCounted` with `func run(pk):` (`pk.main.world`, `await pk.wait(s)`, `await pk.shot(name)`), ending in `pk.get_tree().quit()`. Look at what you changed in the running game before saying it is done.
- Two Godot runs at once need a save folder each (`XDG_DATA_HOME`).
- Playing together: `tests/nettest.gd` in two runs, `-- --nethost` and `-- --netjoin` (add `--dig`), after touching anything it shares.

## What the player has asked for (these hold everywhere)
- Plain, everyday American English in all text. "Hero", not "tamer". No quaint or clipped phrasing. No text cut off; every window fits 640 x 360. As few words as will do: a slot with nothing in it says "Empty".
- **Everything faces the right way.** Edges down or ahead, never on top; from the front a sword stands upright and thin beside him, an axe is seen head on and covers the hand; the far arm is behind the body; elbows hang. He has reported this kind of mistake many times: look at every weapon on all eight sides after any change (`_holds` checks the rules).
- People: anime style, large heads, two clear eyes, calm faces; men's eyes for men and women's for women; no beard on a woman, no girl's hair on a man; clothes in one piece. Creatures are one whole body, never separate shapes, and turn to face you.
- Card art and the look of cards do not change. A deck gives nothing in a fight. How rare a copy is changes its looks and its price, never a match. No flavor text on cards.
- No ring round a boss, few rings of shots, and nothing may trap the hero. Every blow is seen coming: `CUE` is 0.42 s and nothing shortens it. Health of the easy card players is not lowered.
- A damaged card is restored face up: dirt hides it, and wiping it off is how you find out what it is. He noticed at once when only its back was cleaned: work by hand must be done to the thing itself. Three steps (clean, flatten, mend) and nothing to paint: he did not like that part.
- Whoever is underground shows how they got there: a ladder stands near them (`DigLadder`).
- **Everything to build stands in one kind of list** (`BuildList`), in the shop and under it: it opens with what to do next and why, a page is about a screen long, and what is locked is only small pictures at its end. What something adds is told against what is there now.
- Nobody gives anything for nothing: whoever is met underground needs something done first (`DigRescue`).
- Wood takes an axe and rock a pickaxe, never a weapon (`World.needs_tool`).
- The first lantern shows two tiles into the rock, and a cavern nobody has found is dark, never drawn as rock (`Dig.DEEPS`, `_lit`).
- An upgrade is a real purchase: what opens at a rank costs a third of a day to a day and a half of what a shop earns then (`DB.MODEL_GOLD`; the earnings stand with it).
- Nothing in the ground grows back. Whatever looks like a tree, a rock or a plant can be gathered. Resources are scarce and set into the rock.
- Sounds are made from recordings of real things, bright and short; no synthesizer, no rising chimes, nothing muffled, no long horns. Songs are three to five minutes long, played on recordings of real instruments, one for each layer, and no string in them is harsh or loud. Tunes are simple: mostly by step, one short thought that comes back, room to breathe, nobody playing over them, every note in tune and on the beat (`art_src/music`, `score.check`).
- What works by itself looks after itself: the digging machine goes round what it can't cut, unloads at the lift and comes back (`DigRig`). No screen in between lasts longer than about a second.
- A find stays rare: 30 to 50 damaged cards in a layer, no more (`Dig.few_cards`, `DigLife.CARD_IN`; `_sites2400` counts them).
- Every rarity is worth printing, by demand and by how fast it sells, never by paper or time: a mix earns the most at every stage (`dev_tools/rarity.gd` measures it).
- Customers are people: each has a way of talking and something they like. **Whoever speaks answers what is going on right then, in words anybody would use, and the line makes sense by itself.** No quips, riddles or jokes that need explaining: he called those random and inhuman (`data/talk`, `data/scenes`).
- **Nobody pays more than a card is worth.** They offer less, you may ask for up to the full price, and how keen they look says how close they go (`G.haggle_setup`, `haggle_ask`). No names to remember either: people say theirs, and you show them a card that suits them (`Wish`).
- The shop is closed on Saturday and Sunday. What there will be to do then is his to decide.
- The numbers and words of the cards are his (`HIS_FOLK`, `HIS_SPELLS` in the tests).
- **A card has one price: what it is worth today** (`G.worth`). Never show two, and never explain the difference.
- **Nothing you wear touches the shop** (prices, sales, customers). Gear is for fighting.
- **Abilities come from armor and there are no classes** (`Abil`, `src/abil.gd`): each piece has one, each place has abilities of its own and none is on two places, whoever makes a piece picks it, and its strength goes by the level of the piece, never by its quality. Weapons and armor ask for a stat (Strength, Dexterity, Intelligence, Vitality).
- A mix is a mix: no creature more than about a quarter of a batch, never the same one twice running; staff the same (`Buyers.plan`, `G.staff_reprint`).
- A boss looks like nobody else: no small copies of it among ordinary enemies. Its guards have a look of their own.
- Whatever can end by a rule (a match after round 20) says so before it does.
- Gold from fighting stays small: the shop is where money is made. Few pop-ups. No hands or arms at the stations. Story is on hold, and so is the look of the bosses until he has played them.
- He looks at pictures of the running game. Finished work comes with them.

## Under the shop
- **Where enemies live** (2.4.0, he asked for "mini dungeons or cities", not small and bland): `src/dig_sites.gd` (`DigSites`: where each lies, cut into the rock, filled, its gates and leader) and `art_src/sites240.py`, which draws the plans and says what each layer builds with (`data/sites.json`; rerun it after a change). **Saves count on their numbers: never change a plan's size, rooms, or the order of its packs, folk, chests and gates**; pieces may change. Goods that can be broken open: `DB.STORES` ("gd_" pieces). Look at a place in the running game from above and as it is played.
- `src/dig.gd` (`Dig`: the ground, layers, what a save keeps), `dig_gen.gd` (how a layer lies, from the save's seed), `dig_themes.gd` (all that differs between layers), `dig_rooms.gd` (what stands in each cavern), `dig_life.gd` (who lives there, chests, gates, bosses), `dig_things.gd` (lift, hatch, traders, card players, miners, lodes), `dig_danger.gd` (one danger a layer), `dig_rescue.gd` (people who need help), `dig_build.gd` with `dig_menu.gd` and `dig_shelf.gd` (building), `dig_machines.gd` (F picks one up and sets it down: `"also"` in `Town.things`; the digging machine's own upgrades: `DB.RIG`, `m.up`, its page `rig_window.gd`), `dig_rig.gd` (how it finds its way: `m.way`, `m.line`, `m.trip`, and what it marks on the map), `dig_rails.gd`, `dig_lift.gd`, `dig_map.gd`, `dig_trade.gd`, `desk_seeds.gd`, `fights_deep.gd` (the last boss).
- `Dig.st()` is the open layer's part of the save (`G.state.dig` for layer 0, `G.state.dig.layers["n"]` for the rest). The ground itself is never saved, only what was dug, filled, laid, built and taken.
- **Layer 0 must come out exactly as it always has** (saves): change nothing in `DigGen` that it draws lots for.
- The lift goes one layer deeper when its lord is beaten and the next travel tool is won (`DigLift.why_not`). `G.state.lift` is how deep it went at once in a shop from before 2.0.0.
- Whoever runs a layer (`Net.mine()`) moves its creatures and machines; what is built, taken or found is shared and taken over by `Dig.synced`. A new thing that stays needs a line there; one that only happens needs a sight (`DigDanger.sight`, `NetShow`).
- A light belongs to the prop it was laid with: take a prop away with `World.take_away`, or its light stays.
- `World.lands()`: above ground only the town's land is laid out. The tests still lay out the twelve old zones.
- Goals: `DB.JOURNAL`; whatever fulfils one calls `G.flag(...)`. Ask for a goal by name (`G.goal_at`), never by number.

## Gear and abilities
- An armor id holds its ability: `"hands_3~0~~firebolt"`. Read it with `Abil.of`, `DB.bare`, `DB.gear_no`; compare pieces with `Abil.plain`. `Abil.need(id)` is what a thing asks for, `G.equip_why(id)` why not. Nothing that gives armor away may give it without an ability (`G.gain_gear` draws one).
- In tests: `G.needs_on = false` (anybody wears anything), `G.lend([ids], level)` (abilities without armor), `G.ask_first = false`.

## Weapons and hands
- `src/hold_pose.gd`: how a thing is held with nothing going on, a table with a row for each way he faces (E SE S SW W NW N NE): `[angle, hand from the shoulder, in front, length seen, how seen]`. How seen: 0 its flat, 1 edge on, 2 carried by a level handle (then the angle is the way the handle points across the ground). `CARRY` blades and wands, `CARRY_LOW` axes and tools, `SHOULDERED` great weapons, `UPRIGHT` staffs.
- The strips in `assets/actors/w[rz]_*.png` have a column for each of 32 angles and rows for these (`Looks.LEVELS`, `Looks.row_of`), all written by `art_src/art401_turned.py`: run it after drawing any weapon. `Arsenal.EDGE` says which side of the picture an edge is on; in a swing it leads, at rest it is the lower side (`Player.edge_over`).
- At rest: `Player.draw_arms` and `elbow_at` (the upper arm hangs), `Looks.aim_held` (the handle runs through the fist). Pictures of any weapon from eight sides, standing, walking and in a blow: `dev_tools/holds`.
- On the back, in the shop: `HoldPose.SLUNG`, `slung`, `spot`, `sway`: the weapon is placed on the body in the round and drawn as that is seen from each side, so it turns with him. Never one place for several sides. A pair lies crossed, close to the body; from the side everything there is seen edge on.
- Swings, charged attacks and shots: `src/player.gd` (`_animate`), `src/arms.gd`, `src/arms_more.gd`, `src/hero_shot.gd`. What a blow or shot touches is asked of `HurtShape`, nothing else. After changing numbers: `--peek --only=bench220`; after changing how things hit: `dev_tools/aim.gd` (0% for enemies, 1% for bosses); real fights with each weapon: `dev_tools/weapons.gd`.
- Enemies' weapons are part of their sheets: `art_src/art400_folk.py` (`hold`, `held_line`: the edge is on the side `E`).

## Where the rest is
- Creatures and bosses: `art_src/art400_*.py` draw them, `src/clay.gd` reads them; whatever wants a picture asks `Clay.pic`. Bosses: `src/boss_book.gd` lists them, `src/boss_fight.gd` is the engine, `src/fights_*.gd` the fights.
- People: `art_src/art400_people.py` (small), `art_src/art360_faces.py` (up close), `src/looks.gd` (what can be chosen).
- Building: `src/build_list.gd` (the list every build menu is made of), `src/shop_list.gd`, `next_shelf.gd`, `station_shelf.gd`, `decor_shelf.gd` in `src/decor_screen.gd`; `src/station_guide.gd` (what each station is for, and what is worth building next).
- The shop: `src/town.gd` (fixtures, customers), `src/buyers.gd` (who buys what), `src/people.gd` with `data/talk` (who they are and what they say), `src/wish.gd` (what else they would like, and the cards you show them), `src/desk_people.gd` (their page), `src/crew.gd` (staff: they work noon to 8, ask `Crew.here`), `src/half_done.gd` (a card half restored), `src/desk_*.gd` (pages), `src/work_*.gd` (work by hand), `src/ranks.gd` and `src/plans.gd` (what is unlocked), `src/grand_hall.gd`.
- The clock and the week: `G.shop_hours`, `work_hours`, `weekend`; whatever is due some day asks `G.due_in(n)` (working days). Tests of anything else run with `G.all_week` and `G.all_hours` on.
- The card game: `src/ring.gd` and `data/ring_cards.json` (written by `dev_tools/ring_cards.py`). Read `docs/card_rules.md` first, and run the balance checks it names after. He balances cards himself on the artifact "TCG Hero card balance" (`dev_tools/cardboard`).
- Sound: `art_src/foley` (`kit.py` says how; `mix.py` holds how loud each sound is; `set_again.py` what he chose). I cannot hear: he listens on the artifact "TCG Hero sound board" (`dev_tools/soundboard`), and his marks are in its database. Music: `art_src/music/render.py NAME --install`, then `mix.py` and an import; `Sfx.begins` goes on with a song where it stopped.
- Playing together: `src/net_meet.gd` (finding), `src/net_link.gd` (the line, encrypted), `src/net.gd`, `src/net_show.gd`. Whatever one player sees or hears, everyone there must. Check every value that comes from another game where it arrives.
- The film: `dev_tools/film`. The title, the opening and the lift share one picture of the ground cut open (`src/cut_view.gd`).

## Saves
- Six slots. `G._migrate` brings a save up to date; `G._below` moves a shop from before 2.0.0 under the ground and keeps a copy of it beside it (`save_N_before_2.0.json`). `G.bring_tests` fetches the saves of the digging tests once.
- `tests/old_saves` has one from six versions; `_new371` and `_new2000` open them. After changing how a save is opened or where the shop stands: both, and `dev_tools/old_saves.gd` for a picture.

## Shipping
`config/version` in project.godot, a "**Changes in X.Y.Z**" block in the README above the last one, import, export "Windows Desktop" and "Linux", load-test (`--headless --quit-after 1500 -- --loadtest=7`, with a save 7 in the data folder), play the exported build with a real pointer (`dev_tools/hands.py`), zip each folder with the README beside the game. Everyone who plays together needs the same version.
