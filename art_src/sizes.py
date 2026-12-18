"""How tall each creature stands, in pixels, next to the tamer (26 px).
Heights include ears, horns and antlers. Small creatures are kept a little larger than life so they keep their detail. Anything not listed keeps the height its body plan gives it."""
TAMER = 26
HEIGHT = dict(
    # rabbits, rodents and other small things: knee-high or less
    meadow_hopper=17, snow_hare=17, leaf_hare=18, acorn_squirrel=14, prairie_pup=15, surf_otter=11, tidepool_snail=12,
    sand_skink=10, clay_lizard=10, blind_newt=10, shard_lizard=12, ember_salamander=11, grass_viper=11, mud_eel=11,
    bog_toad=14, rot_toad=14, tide_crab=11, gloom_bat=12, soot_bat=12, cave_bat=12,
    # insects are giants by real standards, but still below the knee
    honey_beetle=13, bone_beetle=11, tomb_scarab=11, prism_moth=14, puff_moth=14, furnace_beetle=15, ore_crawler=16,
    thorn_spider=17, stalker_spider=17, dune_scorpion=19,
    # birds
    bramble_hen=14, salt_gull=12, snowcap_penguin=15, hollow_owl=17, ember_owl=17, storm_hawk=17, carrion_bird=17,
    harbor_pelican=17, reed_heron=23, dune_strider=34, steppe_runner=34,
    # dogs, cats, pigs, sheep: up to the waist
    burrow_fox=15, thorn_fox=16, dust_jackal=18, frost_lynx=18, moss_wolf=21, ash_hound=21, laughing_hyena=21,
    thistle_boar=18, harvest_boar=18, pasture_ram=21, quartz_ram=21, thunder_ram=22, mesa_ram=22,
    # big grazers and bears: shoulder at the tamer's chest or above, antlers well over the head
    clover_stag=32, star_stag=37, maple_stag=42, winter_elk=44, elder_bear=28, woolly_yak=32, plains_bison=33,
    # reptiles and sea beasts
    marsh_snapper=15, dome_tortoise=20, shelf_tortoise=20, fen_croc=15, tusk_seal=15, shore_seal=16,
    sun_cobra=17, gem_serpent=18, archive_serpent=18, tunnel_worm=22, sea_serpent=30, ember_drake=30,
    geode_crab=16, stalag_crab=16,
    # slimes, spirits and plants
    dew_slime=12, mire_slime=12, tar_slime=12, magma_slime=12, spore_slime=12, gloom_slime=12, mimic=15,
    rime_wisp=16, glimmer_wisp=16, dust_devil=18, candle_wisp=16, lantern_jelly=20, reef_jelly=16,
    capling=15, glow_capling=15, bark_stumpkin=16, elder_morel=34, prickle_walker=22, bloom_shambler=22, scarecrow=28, mycelid=24,
    # two-legged
    cinder_imp=18, fern_raptor=28, rib_stalker=28, gargoyle=26,
    # golems tower over the tamer
    # the island bosses: as tall as their cell allows, the long low ones less
    boss_desert=74, boss_tundra=70, boss_swamp=52, boss_volcanic=62, boss_crystal=80, boss_coast=62, boss_autumn=80, boss_fungal=80, boss_steppe=66, boss_barrens=72,
    gourd_golem=20, rust_knight=28, sandstone_golem=34, lava_golem=36, stone_sentinel=37, ice_golem=38, crystal_golem=40, bone_colossus=42,
)
