# 1.27.0: the creature cards, one row each. python3 cards.py writes data/ring_cards.json. The numbers are tuned with tests/balance.gd; the words are the card's own.
# id: (cost, attack, health, speed 1-9, keywords, fx, n, words on the card, what it is good for)
C = {
# ---- Greenmeadow
"meadow_hopper": (1, 2, 2, 9, "swift", "", 0, "", "Attacks before almost anything. Finish off weak creatures with it."),
"thistle_boar": (2, 3, 4, 5, "trample", "", 0, "", "Put it in front of something small. The extra damage goes through."),
"clover_stag": (2, 1, 5, 5, "", "near_grow", 1, "Allies next to it have +1 attack and +1 health.", "Play it in the center, so that it helps two creatures."),
"dew_slime": (1, 2, 2, 3, "regenerate", "", 0, "", "Has to be killed twice, and hits harder than most for 1 spirit."),
"bramble_hen": (1, 1, 4, 6, "guard", "", 0, "", "Cheap protection when you have an empty lane."),
"burrow_fox": (1, 1, 3, 7, "", "play_draw", 1, "When played: draw a card.", "Always useful: you get a new card for it."),
"honey_beetle": (1, 1, 3, 5, "", "play_heal", 3, "When played: you heal 3.", "Buys you time when you are behind."),
"pasture_ram": (3, 2, 7, 5, "", "hurt_atk", 1, "Each time it takes damage: +1 attack.", "Put it in front of something weak and let it grow."),
# ---- Thornwood
"moss_wolf": (2, 3, 3, 5, "", "kill_grow", 2, "When it kills a creature for the first time: +2 attack and +2 health.", "Feed it something weak early."),
"capling": (1, 1, 2, 2, "", "end_grow", 1, "End of round: +1 attack and +1 health.", "Play it early in an empty lane, and protect it."),
"bark_stumpkin": (2, 1, 6, 1, "regenerate", "end_health", 1, "End of round: it gains 1 health.", "Blocks a big creature for most of the game."),
"hollow_owl": (2, 2, 2, 7, "flying", "face_draw", 1, "When it hits your opponent: draw a card.", "Put it in an empty lane."),
"thorn_spider": (2, 2, 4, 5, "", "play_stun", 1, "When played: stun the creature facing it.", "Stops a big attack for one round."),
"fern_raptor": (3, 3, 3, 7, "", "first_twice", 1, "Attacks twice on the round it is played.", "Save it for an empty lane or a hurt creature."),
"elder_bear": (4, 5, 9, 4, "", "", 0, "", "The most attack and health you can get for 4 spirit."),
"gloom_bat": (1, 1, 2, 8, "flying,lifelink", "", 0, "", "Heals you a little every round in an empty lane."),
# ---- Emberleaf Vale
"leaf_hare": (1, 3, 1, 7, "", "straight", 0, "Always attacks your opponent.", "Slips past big creatures. Good for the last few points of damage."),
"acorn_squirrel": (2, 1, 4, 6, "", "end_spirit", 1, "End of round: you gain 1 spirit.", "Play it early and protect it. Your big cards come sooner."),
"maple_stag": (3, 3, 5, 4, "", "end_heal_allies", 2, "End of round: your other creatures heal 2.", "Keeps two strong creatures alive."),
"harvest_boar": (3, 3, 6, 4, "", "play_regain", 1, "When played: your last used spell returns to your hand.", "Play it after your best spell to use it again."),
"gourd_golem": (3, 2, 7, 2, "guard", "die_allies_atk", 2, "When it dies: your creatures gain +2 attack.", "Protects you, and leaves the others stronger."),
"ember_owl": (2, 1, 4, 7, "flying", "surge", 2, "Deals 2 more damage to your opponent.", "Hits hard in an empty lane, hardly at all in a full one."),
"thorn_fox": (2, 3, 3, 7, "", "hurt_weaken", 1, "Creatures that attack it lose 1 attack.", "Wears down a creature that stays in front of it."),
"scarecrow": (4, 3, 9, 2, "guard", "alone", 4, "+4 attack while it is your only creature.", "Play it when you have lost everything else."),
# ---- Saltwind Coast
"tide_crab": (1, 2, 3, 3, "", "play_push", 1, "When played: move the creature facing it one lane over.", "Gets a big creature out of the way."),
"salt_gull": (1, 1, 1, 6, "flying", "play_steal", 1, "When played: steal 1 spirit from your opponent.", "Play it when your opponent is saving up."),
"shore_seal": (1, 1, 4, 2, "", "near_less", 1, "Allies next to it take 1 less damage.", "Put it in the center between two creatures."),
"reef_jelly": (1, 1, 3, 4, "", "hurt_poison", 1, "Poisons creatures that attack it.", "Put it in front of something with a lot of health."),
"tidepool_snail": (1, 1, 3, 1, "sturdy", "", 0, "", "Small attacks hardly hurt it."),
"surf_otter": (2, 3, 2, 8, "", "pierce", 0, "Its attacks ignore wards, Sturdy and Flying.", "The answer to creatures that are hard to hurt."),
"sea_serpent": (5, 5, 8, 4, "", "play_bounce_all", 2, "When played: return enemy creatures that cost 2 or less to hand.", "Clears the way against a deck of cheap creatures."),
"harbor_pelican": (3, 2, 4, 6, "flying", "play_refill", 3, "When played: draw until you have 3 cards.", "Play it last, once the rest of your hand is on the table."),
# ---- Mirefen
"bog_toad": (2, 2, 4, 3, "", "play_swallow", 2, "When played: swallow the creature facing it if it costs 2 or less, until the toad dies.", "Takes a small creature away for as long as the toad lives."),
"mire_slime": (1, 2, 1, 5, "regenerate", "", 0, "", "Has to be killed twice."),
"reed_heron": (2, 2, 3, 5, "flying", "execute", 2, "What it hits dies if it has 2 health or less left.", "Finishes creatures that others have hurt."),
"marsh_snapper": (3, 2, 7, 2, "thorns", "", 0, "", "A tough body that hurts whatever attacks it."),
"mud_eel": (1, 1, 3, 7, "", "hurt_face", 1, "Each time it takes damage: your opponent takes 1.", "Your opponent pays for every attack on it."),
"lantern_jelly": (2, 0, 5, 5, "", "end_zap_all", 1, "End of round: 1 damage to every enemy creature.", "Wears down many small creatures at once."),
"bloom_shambler": (3, 2, 5, 1, "", "play_volley", 0, "When played: attacks every enemy creature at once.", "Play it when all three enemy lanes are full."),
"fen_croc": (4, 5, 6, 4, "", "bully", 0, "Deals double damage to creatures with less health than it.", "Beats anything smaller than itself."),
# ---- Sporehollow
"glow_capling": (1, 1, 4, 2, "", "end_heal_me", 1, "End of round: you heal 1.", "A little health every round for a very long time."),
"spore_slime": (1, 1, 1, 3, "", "die_poison_all", 1, "When it dies: poison every enemy creature.", "Let it die when your opponent has three creatures."),
"mycelid": (2, 2, 4, 4, "", "play_weaken", 2, "When played: the creature facing it loses 2 attack.", "Makes a strong attacker weak for the whole match."),
"puff_moth": (1, 0, 3, 7, "flying", "face_weak", 2, "The creature facing it has 2 less attack.", "Put it in front of their best attacker."),
"rot_toad": (2, 2, 4, 3, "", "die_stun_all", 1, "When it dies: stun every enemy creature.", "Buys you a whole round when it falls."),
"stalker_spider": (3, 3, 5, 5, "poison", "prey", 0, "Deals double damage to stunned or poisoned creatures.", "Its first attack poisons. The ones after that hit twice as hard."),
"shelf_tortoise": (3, 2, 6, 1, "guard", "hurt_heal_me", 1, "Each time it takes damage: you heal 1.", "Takes the blows for you and heals you for them."),
"elder_morel": (5, 3, 9, 1, "", "end_allies_grow", 1, "End of round: your other creatures gain +1 attack and +1 health.", "Wins long games when you have other creatures."),
# ---- Stormcrag Steppe
"steppe_runner": (1, 2, 1, 7, "charge", "", 0, "", "Hits for 4 the round you play it."),
"prairie_pup": (1, 2, 2, 6, "", "near_first", 0, "Allies next to it attack first.", "Put it beside something slow and strong."),
"thunder_ram": (3, 3, 3, 6, "charge,trample", "", 0, "", "Breaks through a small creature the round you play it."),
"grass_viper": (2, 1, 4, 8, "swift,poison", "", 0, "", "Poisons before the other creature can attack."),
"storm_hawk": (3, 2, 3, 8, "flying", "play_rally", 2, "When played: your other creatures have +2 attack this round.", "Play it last, on the round you want to win."),
"plains_bison": (5, 4, 6, 4, "", "herd", 1, "Costs 1 less for each creature you have in play.", "Fill two lanes first. Then it costs 3."),
"dust_devil": (2, 5, 3, 9, "", "end_return", 0, "End of round: it goes back to your hand.", "5 damage every round, as long as you can pay for it."),
"stone_sentinel": (5, 4, 10, 1, "guard", "end_zap", 2, "End of round: 2 damage to the creature facing it.", "Protects you and wears down what stands in front of it."),
# ---- Sunscar Dunes
"dune_scorpion": (2, 2, 4, 7, "poison", "", 0, "", "Wears down even the biggest creature over a few rounds."),
"sand_skink": (1, 2, 1, 8, "", "die_draw", 1, "When it dies: draw a card.", "Trade it for something. You get a card back."),
"prickle_walker": (2, 2, 5, 1, "thorns", "", 0, "", "Good against many weak or double attacks."),
"sun_cobra": (3, 2, 4, 6, "", "play_ping", 3, "When played: 3 damage to the creature facing it.", "Often kills something the moment you play it."),
"dust_jackal": (2, 1, 3, 7, "", "pack", 2, "+2 attack for each other creature you have in play.", "Weak alone. Strong with two others."),
"dune_strider": (2, 2, 2, 6, "", "twice", 0, "Attacks twice each round.", "Anything that adds attack counts double on it."),
"dome_tortoise": (3, 2, 10, 1, "guard", "rod", 0, "Enemy spells can only target this creature.", "Keeps your best creature safe from spells."),
"sandstone_golem": (4, 4, 7, 1, "", "cap", 2, "Never takes more than 2 damage at once.", "Big attacks are wasted on it."),
# ---- Bone Barrens
"bone_beetle": (1, 1, 2, 4, "", "mourn_grow", 1, "When an ally dies: +1 attack and +1 health.", "Play it before you start trading creatures."),
"carrion_bird": (2, 0, 3, 6, "flying", "grave_atk", 1, "+1 attack for each of your dead creatures.", "Weak early, very strong late."),
"laughing_hyena": (2, 2, 3, 7, "", "mourn_face", 2, "When an ally dies: your opponent takes 2 damage.", "Makes every trade hurt your opponent."),
"clay_lizard": (1, 1, 2, 6, "regenerate", "enrage", 2, "+2 attack while it is damaged.", "Hits for 3 once something has hurt it, and has to be killed twice."),
"rib_stalker": (3, 4, 4, 5, "", "kill_ward", 0, "When it kills a creature: it gains a ward.", "Every kill makes it safe for another round."),
"tar_slime": (2, 2, 5, 1, "", "hurt_stun", 0, "Stuns creatures that attack it.", "Makes a big attacker miss every other round."),
"mesa_ram": (3, 2, 5, 4, "", "center", 3, "+3 attack in the center lane.", "Keep the center lane free for it."),
"bone_colossus": (6, 4, 6, 1, "", "cheap_grave", 1, "Costs 1 less for each of your dead creatures.", "Cheap once a few of your creatures have died."),
# ---- Emberfall
"cinder_imp": (2, 2, 4, 7, "", "play_face", 2, "When played: 2 damage to your opponent.", "Damage nobody can block."),
"magma_slime": (2, 2, 3, 3, "", "die_ping", 3, "When it dies: 3 damage to the creature facing it.", "Usually takes its killer with it."),
"ash_hound": (2, 5, 2, 5, "", "", 0, "", "The most attack you can get for 2 spirit. It won't last long."),
"ember_salamander": (2, 4, 5, 5, "", "asleep", 0, "Sleeps through the round it is played.", "Strong for its cost, if you can wait a round."),
"lava_golem": (5, 6, 9, 1, "", "die_quake", 3, "When it dies: 3 damage to every other creature.", "Dangerous to kill. Play it alone."),
"soot_bat": (2, 2, 2, 8, "flying", "play_untrap", 0, "When played: destroy your opponent's traps.", "Play it before your best creature."),
"furnace_beetle": (3, 3, 6, 3, "", "spell_power", 1, "Your damage spells deal 1 more damage.", "Belongs in a deck with many damage spells."),
"ember_drake": (5, 3, 6, 6, "flying", "play_zap_all", 2, "When played: 2 damage to every enemy creature.", "Clears small creatures and stays in the air."),
# ---- Glimmer Highlands
"shard_lizard": (2, 1, 5, 7, "", "end_atk", 1, "End of round: +1 attack.", "Hits harder every round it lives."),
"prism_moth": (1, 1, 1, 7, "flying", "play_ward_near", 0, "When played: allies next to it gain a ward.", "Play it between two creatures."),
"crystal_golem": (5, 4, 7, 1, "", "end_ward", 0, "End of round: it gains a ward.", "Blocks the first hit of every round."),
"geode_crab": (3, 3, 6, 2, "", "die_ward_all", 0, "When it dies: your other creatures gain a ward.", "Let it fall first. The others are safe from the next hit."),
"glimmer_wisp": (2, 2, 3, 6, "", "first_cheap", 1, "Your first spell each round costs 1 less.", "Pays for itself after two spells."),
"quartz_ram": (3, 3, 5, 5, "", "cast_ward", 0, "When you cast a spell: it gains a ward.", "One cheap spell a round keeps it safe."),
"star_stag": (4, 4, 7, 7, "", "untouchable", 0, "Enemy spells can't target it.", "They have to beat it in a fair fight."),
"gem_serpent": (3, 2, 6, 4, "", "steal_atk", 1, "Steals 1 attack from each creature it hits.", "Beats strong attackers in a long fight."),
# ---- Frostreach
"snow_hare": (1, 2, 1, 5, "", "start_ward", 0, "Starts with a ward.", "Survives the first hit, however hard."),
"frost_lynx": (3, 3, 3, 7, "swift,chill", "", 0, "", "Attacks first, and what it hits is weaker right away."),
"tusk_seal": (3, 3, 6, 1, "", "stunner", 0, "Stuns what it hits.", "What faces it attacks only every other round."),
"ice_golem": (4, 8, 10, 1, "", "melt", 3, "End of round: it loses 3 health.", "Huge, but not for long."),
"woolly_yak": (3, 4, 5, 3, "", "hardy", 0, "Can't be stunned, chilled or poisoned.", "Reliable against decks full of tricks."),
"rime_wisp": (2, 1, 4, 6, "", "play_chill_all", 0, "When played: chill every enemy creature.", "Makes a whole round of attacks weaker."),
"snowcap_penguin": (1, 2, 2, 5, "", "play_twin", 0, "When played: draw your other Snowcap Penguin.", "Put two in your deck. One brings the other."),
"winter_elk": (4, 4, 6, 5, "trample,chill", "", 0, "", "Weakens what it hits and runs over what it kills."),
# ---- the caves
"cave_bat": (2, 2, 2, 7, "flying", "weakest", 0, "Attacks the weakest enemy creature, in any lane.", "Finishes off hurt creatures wherever they are."),
"ore_crawler": (3, 3, 6, 4, "", "play_break", 0, "When played: destroy your opponent's newest utility card.", "Play it after they have paid for something good."),
"blind_newt": (2, 2, 4, 6, "", "end_heal_one", 1, "End of round: it heals 1.", "Shrugs off small attacks."),
"stalag_crab": (3, 3, 6, 2, "", "hidden", 0, "Takes no damage on the round it is played.", "Safe to put in front of anything."),
"gloom_slime": (2, 1, 3, 3, "", "die_spirit", 2, "When it dies: you gain 2 spirit.", "Pays for your next big card."),
"tunnel_worm": (4, 3, 5, 3, "", "play_eat", 4, "When played: destroy the creature facing it if it has 4 health or less.", "Hurt something first, then play the worm."),
# ---- the ruins
"rust_knight": (3, 3, 5, 2, "guard,regenerate", "", 0, "", "Protects you, and has to be killed twice."),
"tomb_scarab": (2, 1, 4, 4, "", "end_draw", 1, "End of round: draw a card.", "A card every round, as long as it lives."),
"candle_wisp": (2, 3, 1, 7, "", "die_return", 0, "When it dies for the first time: it goes back to your hand.", "Two creatures for the price of one, a round apart."),
"mimic": (3, 3, 6, 3, "", "play_mimic", 0, "When played: it copies the attack and health of the creature facing it.", "The bigger the creature facing it, the better."),
"gargoyle": (4, 3, 6, 4, "flying,sturdy", "", 0, "", "Creatures on the ground can't hurt it."),
"archive_serpent": (4, 3, 9, 3, "", "cast_atk", 2, "When you cast a spell: +2 attack this round.", "Save up a few cheap spells for it."),
# ---- the bosses
"boss_broodmother": (6, 5, 9, 6, "", "end_spawn", 0, "End of round: a spiderling with 1 attack and 1 health fills an empty lane.", "Fills your side on its own."),
"boss_king_slime": (6, 5, 9, 2, "", "die_split", 4, "When it dies: it splits into two slimes with 2 attack and 4 health.", "Has to be beaten three times."),
"boss_iron_warden": (6, 4, 11, 1, "guard,thorns", "end_heal", 3, "End of round: it heals 3.", "The best wall in the game."),
"boss_wyrm": (6, 6, 8, 5, "flying", "play_quake", 3, "When played: 3 damage to every other creature.", "Play it when your own side is empty."),
"boss_lich_owl": (5, 3, 7, 7, "flying", "cast_draw", 1, "When you cast a spell: draw a card.", "Every spell brings the next one."),
"boss_hollow_stag": (6, 5, 11, 6, "", "lead", 1, "Your other creatures have +1 attack and Trample.", "Turns two small creatures into a real threat."),
"boss_desert": (6, 11, 14, 1, "", "slow", 0, "Attacks every other round.", "The strongest attack in the game, half the time."),
"boss_tundra": (6, 4, 11, 1, "", "foes_weak", 1, "Enemy creatures have 1 less attack.", "Small creatures can hardly hurt you."),
"boss_swamp": (6, 6, 10, 5, "", "kill_again", 0, "When it kills a creature: it attacks again.", "One weak creature in front of it is not enough."),
"boss_volcanic": (6, 6, 9, 5, "", "end_face", 2, "End of round: your opponent takes 2 damage.", "Wins the game by itself if nobody stops it."),
"boss_crystal": (6, 4, 10, 2, "", "cast_zap_all", 2, "When you cast a spell: 2 damage to every enemy creature.", "Two cheap spells clear the table."),
"boss_coast": (6, 5, 10, 3, "", "end_bounce", 0, "End of round: the creature facing it goes back to hand.", "Nothing stays in front of it for long."),
"boss_autumn": (6, 5, 10, 2, "", "others_return", 0, "When one of your other creatures dies: it goes back to your hand.", "You never run out of creatures."),
"boss_fungal": (6, 5, 10, 1, "", "end_heal_all", 2, "End of round: you and your creatures heal 2.", "Wears your opponent down in a long game."),
"boss_steppe": (6, 7, 7, 9, "swift,trample", "", 0, "", "Attacks first, and most of the damage goes through."),
"boss_barrens": (6, 5, 8, 4, "lifelink", "play_raise", 0, "When played: your last dead creature returns to an empty lane.", "Two creatures for the cost of one."),
"boss_final": (7, 7, 11, 4, "", "play_destroy_all", 0, "When played: destroy every other creature.", "Play it when you are losing."),
}
DECK = {
"rush": "meadow_hopper thistle_boar fern_raptor leaf_hare ember_owl steppe_runner thunder_ram storm_hawk dust_devil dune_strider cinder_imp ash_hound ember_salamander surf_otter cave_bat snow_hare frost_lynx hollow_owl mesa_ram boss_steppe boss_volcanic salt_gull winter_elk ice_golem sun_cobra boss_swamp",
"wall": "bramble_hen bark_stumpkin elder_bear gourd_golem scarecrow tidepool_snail reef_jelly marsh_snapper shelf_tortoise stone_sentinel prickle_walker dome_tortoise sandstone_golem tar_slime crystal_golem woolly_yak tusk_seal stalag_crab blind_newt rust_knight gargoyle boss_iron_warden boss_fungal glow_capling maple_stag honey_beetle mire_slime geode_crab gloom_bat boss_desert pasture_ram clay_lizard",
"control": "thorn_spider thorn_fox tide_crab sea_serpent bog_toad reed_heron lantern_jelly bloom_shambler mycelid puff_moth rot_toad stalker_spider spore_slime grass_viper dune_scorpion sun_cobra ember_drake gem_serpent rime_wisp ore_crawler tunnel_worm soot_bat mimic harbor_pelican boss_tundra boss_coast boss_wyrm boss_final fen_croc magma_slime",
"pack": "clover_stag shore_seal prairie_pup plains_bison dust_jackal prism_moth storm_hawk elder_morel maple_stag boss_hollow_stag boss_broodmother snowcap_penguin dew_slime acorn_squirrel capling bloom_shambler geode_crab boss_fungal gourd_golem",
"death": "bone_beetle carrion_bird laughing_hyena bone_colossus rib_stalker sand_skink candle_wisp gloom_slime magma_slime spore_slime gourd_golem rot_toad boss_barrens boss_autumn boss_king_slime dew_slime lava_golem moss_wolf mud_eel geode_crab",
"spell": "glimmer_wisp quartz_ram archive_serpent furnace_beetle harvest_boar boss_lich_owl boss_crystal burrow_fox tomb_scarab star_stag shard_lizard harbor_pelican acorn_squirrel"}
TAGS = {k: [d for d in DECK if k in DECK[d].split()] for k in C}
if __name__ == "__main__":
    for d in DECK:
        for k in DECK[d].split(): assert k in C, k
    print("no kind of deck:", [k for k in C if not TAGS[k]])
    import json, sys
    out = {k: {"cost": v[0], "atk": v[1], "hp": v[2], "spd": v[3], "kw": [x for x in v[4].split(",") if x], "fx": v[5], "n": v[6], "text": v[7], "tip": v[8], "deck": ",".join(TAGS[k])} for k, v in C.items()}
    print(len(out), max(len(v[7]) for v in C.values()), max(len(v[8]) for v in C.values()))
    fx = [v[5] for v in C.values() if v[5]]; print(len(fx), len(set(fx)), [f for f in set(fx) if fx.count(f) > 1])
    from collections import Counter; print(sorted(Counter(v[0] for v in C.values()).items()))
    if len(sys.argv) > 1: open(sys.argv[1], "w").write("{\n" + ",\n".join('\t%s: %s' % (json.dumps(k), json.dumps(v)) for k, v in out.items()) + "\n}\n")
