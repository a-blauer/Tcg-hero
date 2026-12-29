# The card ledger

Written by `tests/balance.gd` (run it with `--balance`); do not edit by hand. What sets each thing apart comes from `data/card_roles.json`; the rules every card must keep are in CLAUDE.md under "Card design rules". "Win %" is, over 12000 simulated matches of random decks between careful players, how often a deck with the card in it won, then how often the player who played it won (the first is the fair measure: a dear card is played late, in games often already won). A card whose decks win more than 6 points away from the average of cards of its cost is flagged (dear cards as a whole win a little less: they are a burden early in a match).

## Keywords

| Keyword | What it does | What sets it apart | Creatures |
|---|---|---|---|
| Guard | Enemies that would hit you attack this creature instead, for 1 less damage. | Takes the player's blows for them, a little softened: a wall for the face. | 8 |
| Swift | Attacks before creatures without Swift. | Attacks before every creature that is not made to go first. | 4 |
| Charge | +2 attack on the round it is played. | Hits hardest on the round it lands, then it is an ordinary body. | 2 |
| Flying | Creatures that can't fly deal only 1 damage to it. | Creatures on the ground can barely hurt it (1 damage). | 15 |
| Trample | Extra damage from a killing hit carries over to your opponent. | The only way extra damage on a creature reaches the player. | 4 |
| Lifelink | You heal for the damage it deals to your opponent. | Turns damage to the rival player into its player's health. | 2 |
| Poison | What it hits takes 1 damage at the end of every round. | Goes on hurting what it hit after the attack is over. | 2 |
| Thorns | Creatures that attack it take 1 damage. | Hurts whatever strikes it, so attacking it costs something. | 2 |
| Sturdy | Takes 1 less damage from attacks. | Takes 1 less from every creature's blow: strong against many small hits. | 2 |
| Chill | What it hits has 2 less attack until the end of next round. | Weakens what it hits for next round, not just now. | 2 |
| Regenerate | The first time it would die, it stays at 1 health. | Survives its first fall at 1 health. | 2 |

## Spell, utility, trap, gear and field cards

| Card | Kind | Cost | What it does | What sets it apart | Family | Win % |
|---|---|---|---|---|---|---|
| Spark | spell | 1 | Deal 2 damage to a creature. | Cheapest real damage to a creature. | dmg (3) | 52% / 50% |
| Venom | spell | 1 | Deal 1 damage to a creature and poison it for 1 more each round. | Small damage that keeps going. |  | 53% / 50% |
| Mend | spell | 1 | Heal one of your creatures by 3. | Heals one of your creatures. |  | 52% / 53% |
| Whetstone | spell | 1 | Give one of your creatures +2 attack for the match. | Cheap lasting attack for one creature. | atk (2) | 52% / 52% |
| Quicken | spell | 0 | One of your creatures attacks first this round. | Free: lets one creature strike first. |  | 51% / 50% |
| Recall | spell | 0 | Return one of your creatures to your hand, fully healed. | Free: saves a creature by bringing it home healed. |  | 49% / 48% |
| Kindle | utility | 1 | Next round you gain 1 more spirit. Draw a card. | A card now and a spirit next round. |  | 53% / 52% |
| Firebolt | spell | 2 | Deal 3 damage to a creature. | Mid-sized damage to one creature. | dmg (3) | 52% / 49% |
| Dart | spell | 2 | Deal 3 damage to your opponent. | Cheap damage to the player, skipping the board. | face (2) | 46% / 38% |
| Snare | spell | 1 | Stun a creature. It misses its next attack. | Takes one creature's next blow away. |  | 50% / 45% |
| Barkskin | spell | 1 | One of your creatures gains 3 health. | Cheap lasting health for one creature. | hp (2) | 49% / 53% |
| Ward | spell | 1 | Block the next damage one of your creatures would take. | Blocks one hit on one creature. |  | 49% / 51% |
| Tonic | spell | 1 | You heal 4. | Cheap healing for you. | heal_me (2) | 48% / 46% |
| Insight | utility | 2 | Draw 2 cards. | Plain card draw. | draw (2) | 48% / 46% |
| Spike Pit | utility | 1 | Stays in play. Enemy creatures take 1 damage when played. | Lasting damage to each creature the rival plays. |  | 51% / 48% |
| Focus Stone | utility | 0 | Stays in play. Your damage spells deal 1 more damage. | Free: lasting boost to your damage spells. |  | 49% / 47% |
| Cull | spell | 2 | Destroy a creature with 3 health or less. | Cheap kill, but only for small creatures. | kill (3) | 53% / 50% |
| Wither | spell | 2 | Give a creature -2 attack for the match. | Lasting attack loss on a rival creature. |  | 51% / 43% |
| Gust | spell | 3 | Return an enemy creature to its owner's hand. Draw a card. | Tempo: sends a rival creature home and draws. |  | 49% / 49% |
| Fury | spell | 2 | Give one of your creatures +3 attack for the match. | Big lasting attack for one creature. | atk (2) | 52% / 51% |
| Wellspring | utility | 3 | Stays in play. You gain 1 more spirit every round. Draw a card. | Lasting extra spirit every round. |  | 51% / 60% |
| Healing Spring | utility | 2 | Stays in play. Your creatures heal 1 every round. | Lasting healing for all your creatures. |  | 46% / 42% |
| Scholar's Lantern | utility | 1 | Stays in play. Draw 1 more card every round. | Lasting extra card every round. |  | 50% / 49% |
| Bulwark | utility | 1 | Stays in play. You take 1 less damage from every attack. | Lasting less damage to you. |  | 50% / 48% |
| Fireball | spell | 3 | Deal 5 damage to a creature and 1 to those next to it. | Big damage with splash into the lanes beside. |  | 51% / 50% |
| Hailstorm | spell | 3 | Deal 2 damage to every enemy creature. | Board-wide damage to rival creatures. | dmg_all (2) | 49% / 48% |
| Frenzy | spell | 2 | One of your creatures attacks twice this round. | One creature strikes twice this round. |  | 48% / 46% |
| Banquet | spell | 2 | You heal 6. Draw a card. | Big healing for you, and a card. | heal_me (2) | 48% / 43% |
| Deep Study | utility | 3 | Draw 3 cards. | More card draw, a better rate. | draw (2) | 49% / 50% |
| War Drum | utility | 3 | Stays in play. Your creatures have +1 attack. | Lasting +1 attack for all your creatures. |  | 50% / 52% |
| Banish | spell | 5 | Destroy a creature. | Destroys anything: the dearest answer. | kill (3) | 49% / 70% |
| Meteor | spell | 5 | Deal 6 damage to your opponent. | Big damage to the player: a finisher. | face (2) | 50% / 66% |
| Zap | spell | 1 | Deal 1 damage to a creature. Draw a card. | Tiny damage that replaces itself. |  | 53% / 50% |
| Cleanse | spell | 0 | Cure your creature of poison, stun, chill and lost attack. Heal it by 1. | Free: undoes poison, stun, chill and weakening. |  | 52% / 57% |
| Bargain | utility | 0 | Draw 2 cards. You lose 2 health. | Free card for 1 health. | pact (2) | 54% / 53% |
| Spirit Tap | utility | 0 | Give your creature -1 attack for the match. Gain 2 spirit. | Trades a creature's attack for spirit. |  | 56% / 61% |
| Siphon | spell | 2 | Deal 3 damage to a creature. You heal 2. | Damage to a creature that also heals you. |  | 53% / 53% |
| Rally Cry | spell | 2 | Your creatures have +2 attack this round. | Everyone hits harder this round. |  | 48% / 48% |
| Stoneskin | spell | 2 | One of your creatures gains 6 health. | Big lasting health for one creature. | hp (2) | 50% / 47% |
| Mass Mend | spell | 2 | Heal each of your creatures by 2. | Heals all your creatures a little. |  | 50% / 54% |
| Offering | utility | 1 | Sacrifice one of your creatures. Draw 2 cards and gain 1 spirit. | Trades a creature for cards and spirit. |  | 50% / 53% |
| Dispel | spell | 1 | Destroy enemy traps, their newest utility card and the field. | Clears the rival's traps, newest utility and the field. |  | 48% / 47% |
| Snap Trap | trap | 1 | The next creature your opponent plays takes 3 damage. | Hidden damage to the next creature played. |  | 52% / 52% |
| Vengeance | trap | 1 | When one of your creatures dies, your opponent takes 3 damage. | Hidden damage to the rival when yours falls. |  | 48% / 44% |
| Thorn Mail | gear | 1 | It gains 2 health and has Thorns. | Gear: health and Thorns. |  | 55% / 56% |
| Banner | gear | 1 | It and the creatures next to it have +1 attack. | Gear: attack for it and its neighbors. |  | 51% / 52% |
| Full Moon | field | 1 | Every creature has +1 attack. Draw a card. | Field: everyone hits harder, and a card. |  | 50% / 59% |
| Smite | spell | 4 | Deal 7 damage to a creature. | The biggest single-target damage. | dmg (3) | 50% / 52% |
| Chain Lightning | spell | 4 | Deal 3 damage to a creature, 2 to another and 1 to a third. | Damage spread over three creatures. |  | 50% / 50% |
| Crescendo | spell | 2 | Deal 2 damage to a creature, +2 for each spell you cast earlier this round. | Damage that grows with spells cast before it. |  | 51% / 47% |
| Execute | spell | 3 | Destroy a creature with 6 health or less. | Kills mid-sized creatures. | kill (3) | 53% / 53% |
| Plague | spell | 3 | Deal 1 damage to every enemy creature and poison them all. | Poisons the whole rival board. |  | 52% / 50% |
| Soul Pact | utility | 1 | Draw 4 cards. You lose 3 health. | Three cards for 3 health. | pact (2) | 53% / 48% |
| Overcharge | utility | 0 | Gain 2 spirit and draw a card. Next round you gain 2 less. | Spirit now, less next round. |  | 59% / 58% |
| Bone Altar | utility | 2 | Stays in play. Losing a creature deals 1 damage to your opponent. | Each of your falls hurts the rival. |  | 48% / 45% |
| Toll Gate | utility | 1 | Stays in play. Your opponent's spell, trap, gear and field cards cost 1 more. | Makes the rival's non-creature cards dearer. |  | 47% / 45% |
| Pitfall | trap | 1 | The next creature to hit you directly takes 2 damage and is stunned. | Hidden punishment for hitting you directly. |  | 54% / 53% |
| Twin Fang | gear | 1 | Each time it attacks, your opponent also takes 1 damage. | Gear: chip damage to the player on every attack. |  | 49% / 45% |
| Drought | field | 1 | Nothing can heal, neither creatures nor players. | Field: nobody heals. |  | 48% / 33% |
| Frost Nova | spell | 4 | Stun every enemy creature. | Stuns the whole rival board for a round. |  | 47% / 30% |
| Armory | utility | 2 | Stays in play. Creatures you play start with a ward. | Lasting ward on every creature you play. |  | 48% / 45% |
| Hush | trap | 1 | The next spell your opponent casts does nothing. | Hidden counter to the next spell. |  | 51% / 47% |
| Lifeline | gear | 1 | It has Regenerate: the first time it would die, it stays at 1 health. | Gear: Regenerate. |  | 51% / 53% |
| Fog | field | 2 | Spell cards cannot target creatures. | Field: no spell can pick a creature. |  | 47% / 39% |
| Inferno | spell | 6 | Deal 4 damage to every enemy creature. | The biggest board-wide damage. | dmg_all (2) | 48% / 56% |
| Second Wind | spell | 1 | Return your most recently killed creature to your hand. | Brings your last fallen creature back to hand. |  | 50% / 49% |
| Adrenaline | spell | 1 | One of your creatures has +3 attack this round. | Big attack for one creature, this round only. |  | 51% / 52% |
| Wild Growth | spell | 1 | One of your creatures gains +1 attack and +1 health. | Cheap lasting attack and health together. | grow (2) | 53% / 53% |
| Overgrowth | spell | 4 | One of your creatures gains +3 attack and +3 health. | Big lasting attack and health together. | grow (2) | 50% / 61% |
| Verdant Surge | spell | 2 | Each of your creatures gains +1 attack and +1 health. | Lasting +1/+1 for your whole board. |  | 47% / 48% |
| Hallowed Lane | utility | 2 | Your creature in this lane has +1 attack and takes 1 less damage. | Makes one of your lanes stronger for good. |  | 50% / 49% |
| Summoning Circle | utility | 2 | The next creature you play has +2 attack and +2 health. | Boosts the next creature you play. |  | 49% / 48% |
| Totem of Vigor | utility | 2 | Stays in play. Creatures you play start with +2 health. | Lasting extra health on every creature you play. |  | 47% / 47% |
| Kindred Fury | spell | 1 | Give a creature +1 attack for each creature you have. | One creature carries the strength of your whole side for the match: better with a full board. |  | 51% / 54% |
| Pack Unity | spell | 1 | If you have 3 creatures in play, they have +2 attack this round. | The cheapest big attack there is, but only with all three lanes filled. |  | 54% / 69% |
| Blood Price | spell | 1 | Your creature loses 2 health and deals 3 damage to the one facing it. | Your creature pays health to hit the one facing it. |  | 52% / 51% |
| Last Charge | spell | 1 | Sacrifice a creature. The one facing it takes its health as damage. | Your creature falls to hit the one facing it with its health. |  | 51% / 52% |
| Meditate | utility | 1 | Your creature loses all attack. Draw a card for each point, up to 3. | Trades a creature's attack for cards. |  | 48% / 42% |
| Shield Wall | spell | 1 | Your creature skips its next attack. Your others gain a ward. | One creature rests so the others get wards. |  | 50% / 59% |
| Devour | spell | 2 | Sacrifice a creature. Your strongest gains its attack and health. | Merges a creature into your strongest. |  | 47% / 56% |
| Bone Armor | spell | 1 | Your creature loses 2 health. It and the allies next to it gain a ward. | Your creature pays health for wards on it and beside it. |  | 52% / 58% |
| Life for Life | spell | 0 | Sacrifice your creature. You heal by the health it had. Draw a card. | Free: turns a creature into healing and a card. |  | 51% / 49% |
| Blood Rite | spell | 0 | You lose 2 health. One of your creatures gains +2 attack. | Free: you pay health for attack. |  | 53% / 57% |
| Overexert | spell | 1 | Your creature attacks twice this round, then skips its next attack. | Cheap double strike that tires the creature after. |  | 47% / 43% |
| Bog Trap | trap | 1 | The next creature your opponent plays is stunned. | Hidden stun for the next creature played. |  | 48% / 48% |
| Counter Charm | trap | 1 | The next utility card your opponent plays does nothing. | Hidden counter to the next utility card. |  | 46% / 43% |
| Sidestep | spell | 0 | Move your creature one lane over, swapping places if needed. | Free: moves your creature to another lane. |  | 53% / 55% |
| Shove | spell | 1 | Move an enemy creature one lane over, swapping places if needed. | Moves a rival creature to another lane. |  | 52% / 51% |
| Tidal Wave | spell | 3 | Return all enemy creatures with 3 health or less to hand. | Sends every small rival creature home. |  | 47% / 46% |
| Mirror Image | spell | 2 | Copy your creature into an empty lane. The copy has 1 health. | Copies your creature as a fragile double. |  | 49% / 43% |
| Doppelganger | spell | 4 | Copy an enemy creature into your empty lane at half health. | Steals a copy of a rival creature. |  | 47% / 34% |
| Steal Strength | spell | 2 | An enemy creature loses 2 attack this round. Yours facing it gains 2. | Moves attack from their creature to yours for the round. |  | 47% / 41% |
| Silence | spell | 1 | A creature loses its keywords and its text for the match. | Strips keywords and ability for good. |  | 50% / 43% |
| Weary | spell | 2 | An enemy creature misses its next two attacks. | Takes two blows away from one creature. |  | 49% / 43% |
| Disarm | spell | 0 | An enemy creature has 2 less attack this round. | Free: a rival creature hits for 2 less this round. |  | 54% / 53% |
| Provoke | spell | 1 | One of your creatures has Guard this round and gains 2 health. | Guard this round, and lasting health. |  | 51% / 50% |
| Take Wing | spell | 0 | One of your creatures has Flying this round. | Free: Flying this round. |  | 51% / 53% |
| Vampiric Kiss | spell | 0 | One of your creatures has Lifelink this round. | Free: Lifelink this round. |  | 53% / 52% |
| Stampede | spell | 2 | Your creatures gain Trample and +2 attack this round. | Your whole board tramples this round. |  | 47% / 44% |
| Hex | spell | 3 | An enemy creature loses its keywords and its text, and has 1 attack. | Strips a creature and drops its attack to 1. |  | 50% / 42% |
| Shatter | spell | 1 | Destroy a creature's ward and gear. Deal 2 damage to it. | Breaks wards and gear, then hits. |  | 52% / 50% |
| Earthquake | spell | 3 | Deal 3 damage to every creature without Flying, including yours. | Big damage to every ground creature, both sides. |  | 50% / 39% |
| Rummage | utility | 0 | Discard the first card in your hand. Draw 2 cards. | Free: swaps your first card for two. |  | 51% / 53% |
| Kindred Call | utility | 1 | Draw a creature card, or any card if you have none left. | Finds a creature when your hand is all spells. |  | 48% / 42% |
| Arcane Search | utility | 1 | Draw a spell or utility card, or any card if you have none left. | Searches for a spell or utility card. |  | 48% / 46% |
| Exhume | spell | 4 | Your best dead creature returns to an empty lane, at half health. | Brings your best fallen creature back into play. |  | 49% / 40% |
| Return to Earth | utility | 1 | Shuffle your dead creatures back into your deck. Draw a card. | Shuffles your fallen creatures back into the deck. |  | 48% / 54% |
| Gather the Fallen | utility | 2 | Draw a card for each of your creatures that has died, up to 3. | Draws for each creature of yours that has fallen. |  | 47% / 38% |
| Arcane Echo | utility | 1 | Draw a card, and 1 more for each spell you cast earlier this round. | Draws more the more spells you cast before it. |  | 49% / 51% |
| Momentum | utility | 1 | Gain 1 spirit, and 1 more for each spell you cast earlier this round. | Spirit that grows with spells cast before it. |  | 47% / 47% |
| Royal Decree | spell | 1 | No creature attacks this round, yours or theirs. | Stops the fighting for one round, for both sides. |  | 49% / 28% |
| Heirloom | gear | 1 | When it dies: draw 2 cards. | Turns the creature you expect to lose into two cards. |  | 48% / 47% |
| Prism Burst | spell | 2 | Deal 1 damage to a creature, +1 for each creature you have in play. | Cheap damage that grows with your board: weak alone, strong with three creatures. |  | 53% / 51% |
| Ossuary Bell | utility | 2 | Stays in play. When one of your creatures dies, gain 1 spirit. | Each of your falls gives you spirit. |  | 50% / 51% |
| Feather Cloak | gear | 1 | It has Flying. | Gear: Flying for the match. |  | 50% / 51% |
| War Harness | gear | 2 | It has Trample and +1 attack. | Gear: Trample and +1 attack for the match. |  | 46% / 44% |
| Blood Charm | gear | 1 | It has Lifelink and +1 attack. | Gear: Lifelink for the match. |  | 49% / 49% |
| Tower Shield | gear | 2 | It has Guard and +2 health. | Gear: Guard and health for the match. |  | 48% / 44% |
| Thunderstorm | field | 2 | At the end of each round, every creature takes 1 damage. | Field: every creature takes 1 each round. |  | 51% / 37% |
| Blood Moon | field | 2 | Every creature has Lifelink. | Field: every creature has Lifelink. |  | 44% / 53% |

## Creatures

Every one does something no other does. They are the same at every rarity. The numbers are attack, health and speed.

| Creature | Zone | Cost | Atk/Hp/Spd | Keywords | On the card | Good for | Win % |
|---|---|---|---|---|---|---|---|
| Bone Beetle | barrens | 1 | 1/2/4 |  | When an ally dies: +1 attack and +1 health. | Play it before you start trading creatures. | 47% / 40% |
| Bramble Hen | meadow | 1 | 1/4/6 | Guard |  | Cheap protection when you have an empty lane. | 49% / 46% |
| Burrow Fox | meadow | 1 | 1/3/7 |  | When played: draw a card. | Always useful: you get a new card for it. | 50% / 47% |
| Capling | forest | 1 | 1/2/2 |  | End of round: +1 attack and +1 health. | Play it early in an empty lane, and protect it. | 49% / 44% |
| Clay Basker | barrens | 1 | 1/4/6 |  | +2 attack while it is damaged. | Put it in front of something weak. | 51% / 50% |
| Dew Slime | meadow | 1 | 2/2/3 |  | When it dies: a copy with 1 health takes its place. | Holds a lane for two rounds instead of one. | 51% / 48% |
| Gloom Bat | forest | 1 | 1/2/8 | Flying, Lifelink |  | Heals you a little every round in an empty lane. | 49% / 46% |
| Lantern Capling | fungal | 1 | 1/4/2 |  | End of round: you heal 1. | A little health every round for a very long time. | 50% / 47% |
| Honey Beetle | meadow | 1 | 1/3/5 |  | When played: you heal 3. | Buys you time when you are behind. | 50% / 50% |
| Leaf Hare | autumn | 1 | 3/1/7 |  | Always attacks your opponent. | Slips past big creatures. Good for the last few points of damage. | 50% / 49% |
| Meadow Hopper | meadow | 1 | 2/2/9 | Swift |  | Attacks before almost anything. Finish off weak creatures with it. | 51% / 49% |
| Mire Slime | swamp | 1 | 2/1/3 | Regenerate |  | Has to be killed twice. | 49% / 46% |
| Mud Eel | swamp | 1 | 1/3/7 |  | Each time it takes damage: your opponent takes 1. | Your opponent pays for every attack on it. | 50% / 48% |
| Burrow Pup | steppe | 1 | 2/2/6 |  | Allies next to it attack first. | Put it beside something slow and strong. | 50% / 47% |
| Prism Moth | crystal | 1 | 1/1/7 | Flying | When played: allies next to it gain a ward. | Play it between two creatures. | 49% / 46% |
| Puff Moth | fungal | 1 | 0/3/7 | Flying | The creature facing it has 2 less attack. | Put it in front of their best attacker. | 48% / 45% |
| Reef Jelly | coast | 1 | 1/4/4 |  | Poisons creatures that attack it. | Put it in front of something with a lot of health. | 52% / 50% |
| Salt Gull | coast | 1 | 1/1/8 | Flying | When played: steal 1 spirit from your opponent. | Play it when your opponent is saving up. | 53% / 52% |
| Sand Skink | desert | 1 | 2/1/8 |  | When it dies: draw a card. | Trade it for something. You get a card back. | 50% / 47% |
| Shore Seal | coast | 1 | 1/5/2 |  | Allies next to it take 1 less damage. | Put it in the center between two creatures. | 54% / 52% |
| Snow Hare | tundra | 1 | 2/1/5 |  | Starts with a ward. | Survives the first hit, however hard. | 52% / 51% |
| Snowcap Penguin | tundra | 1 | 2/3/5 |  | When played: draw your other Snowcap Penguin. | Put two in your deck. One brings the other. | 50% / 46% |
| Spore Slime | fungal | 1 | 1/1/3 |  | When it dies: poison every enemy creature. | Let it die when your opponent has three creatures. | 51% / 48% |
| Steppe Runner | steppe | 1 | 2/1/9 | Charge |  | Hits for 4 the round you play it. | 53% / 54% |
| Tide Crab | coast | 1 | 2/4/3 |  | When played: move the creature facing it one lane over. | Gets a big creature out of the way. | 51% / 51% |
| Tidepool Snail | coast | 1 | 2/4/1 | Sturdy |  | Small attacks hardly hurt it. | 52% / 54% |
| Acorn Squirrel | autumn | 2 | 1/4/6 |  | End of round: you gain 1 spirit. | Play it early and protect it. Your big cards come sooner. | 51% / 49% |
| Ash Hound | volcanic | 2 | 5/2/5 |  |  | The most attack you can get for 2 spirit. It won't last long. | 49% / 48% |
| Bark Stumpkin | forest | 2 | 1/6/1 |  | End of round: it gains 2 health. | Blocks a big creature for most of the game. | 51% / 49% |
| Pale Newt | cave | 2 | 2/4/6 |  | End of round: it heals fully. | Has to be killed in one round. | 54% / 53% |
| Bog Toad | swamp | 2 | 2/4/3 |  | When played: swallow the creature facing it if it costs 3 or less, until the toad dies. | Takes a small creature away for as long as the toad lives. | 53% / 54% |
| Candle Wisp | ruin | 2 | 3/1/7 |  | When it dies: it goes back to your hand. | Blocks a lane every round for 2 spirit. | 51% / 48% |
| Carrion Bird | barrens | 2 | 0/3/7 | Flying | +1 attack for each of your dead creatures. | Weak early, very strong late. | 52% / 52% |
| Cave Bat | cave | 2 | 2/2/7 | Flying | Attacks the weakest enemy creature, in any lane. | Finishes off hurt creatures wherever they are. | 52% / 49% |
| Cinder Imp | volcanic | 2 | 2/4/7 |  | When played: 2 damage to your opponent. | Damage nobody can block. | 51% / 51% |
| Clover Stag | meadow | 2 | 1/5/5 |  | Allies next to it have +2 attack. | Play it in the center, so that it helps two creatures. | 51% / 52% |
| Dune Scorpion | desert | 2 | 2/4/5 |  | Poisons what it hits for 2 damage every round. | Kills even the biggest creature in a few rounds. | 53% / 54% |
| Dune Strider | desert | 2 | 2/2/6 |  | Attacks twice each round. | Anything that adds attack counts double on it. | 50% / 49% |
| Dust Devil | steppe | 2 | 5/3/9 |  | End of round: it goes back to your hand. | 5 damage every round, as long as you can pay for it. | 51% / 50% |
| Dust Jackal | desert | 2 | 1/3/7 |  | +2 attack for each other creature you have in play. | Weak alone. Strong with two others. | 54% / 55% |
| Russet Owl | autumn | 2 | 1/4/7 | Flying | Deals 2 more damage to your opponent. | Hits hard in an empty lane, hardly at all in a full one. | 51% / 50% |
| Ember Salamander | volcanic | 2 | 4/5/5 |  | Sleeps through the round it is played. | Strong for its cost, if you can wait a round. | 50% / 47% |
| Glimmer Wisp | crystal | 2 | 2/3/6 |  | Your first spell each round costs 1 less. | Pays for itself after two spells. | 48% / 42% |
| Deep Slime | cave | 2 | 1/3/3 |  | When it dies: you gain 3 spirit. | Pays for your next big card. | 53% / 51% |
| Grass Viper | steppe | 2 | 1/4/8 | Swift, Poison |  | Poisons before the other creature can attack. | 49% / 45% |
| Hollow Owl | forest | 2 | 2/2/7 | Flying | When it hits your opponent: draw a card. | Put it in an empty lane. | 49% / 46% |
| Lantern Jelly | swamp | 2 | 0/5/5 |  | End of round: 1 damage to every enemy creature. | Wears down many small creatures at once. | 49% / 42% |
| Cackle Hound | barrens | 2 | 2/3/7 |  | When an ally dies: your opponent takes 2 damage. | Makes every trade hurt your opponent. | 51% / 50% |
| Magma Slime | volcanic | 2 | 2/3/3 |  | When it dies: 3 damage to the creature facing it. | Usually takes its killer with it. | 49% / 44% |
| Moss Wolf | forest | 2 | 3/3/4 |  | When it kills a creature: +2 attack and +2 health. | Feed it weak creatures early. | 50% / 49% |
| Mycelid | fungal | 2 | 2/4/4 |  | When played: the creature facing it loses 2 attack. | Makes a strong attacker weak for the whole match. | 52% / 51% |
| Prickle Walker | desert | 2 | 2/5/1 | Thorns |  | Good against many weak or double attacks. | 51% / 51% |
| Reed Heron | swamp | 2 | 2/4/6 |  | What it hits dies if it has 2 health or less left. | Finishes creatures that others have hurt. | 54% / 54% |
| Rime Wisp | tundra | 2 | 1/4/6 |  | When played: chill every enemy creature. | Makes a whole round of attacks weaker. | 53% / 49% |
| Veil Toad | fungal | 2 | 2/4/3 |  | When it dies: stun every enemy creature. | Buys you a whole round when it falls. | 52% / 49% |
| Shard Lizard | crystal | 2 | 1/5/7 |  | End of round: +1 attack. | Hits harder every round it lives. | 50% / 48% |
| Soot Bat | volcanic | 2 | 2/3/8 | Flying | When played: destroy your opponent's traps. | Play it before your best creature. | 54% / 54% |
| Surf Otter | coast | 2 | 3/2/8 |  | Its attacks ignore wards, Sturdy and Flying. | The answer to creatures that are hard to hurt. | 51% / 50% |
| Tar Slime | barrens | 2 | 2/5/1 |  | Stuns creatures that attack it. | Makes a big attacker miss every other round. | 53% / 53% |
| Thistle Boar | meadow | 2 | 3/4/5 | Trample |  | Put it in front of something small. The extra damage goes through. | 52% / 52% |
| Bramble Fox | autumn | 2 | 3/3/7 |  | Creatures that attack it lose 1 attack. | Wears down a creature that stays in front of it. | 52% / 53% |
| Thorn Spider | forest | 2 | 2/4/5 |  | When played: stun the creature facing it. | Stops a big attack for one round. | 50% / 46% |
| Vault Scarab | ruin | 2 | 1/5/5 |  | End of round: draw a card. | A card every round, as long as it lives. | 49% / 45% |
| Bloom Shambler | swamp | 3 | 2/5/2 |  | Attacks every enemy creature at once. | Best when all three enemy lanes are full. | 50% / 48% |
| Dome Tortoise | desert | 3 | 2/10/1 | Guard | Enemy spells can only target this creature. | Keeps your best creature safe from spells. | 49% / 46% |
| Fern Raptor | forest | 3 | 3/3/7 |  | Attacks twice on the round it is played. | Save it for an empty lane or a hurt creature. | 50% / 51% |
| Frost Lynx | tundra | 3 | 3/3/7 | Swift, Chill |  | Attacks first, and what it hits is weaker right away. | 51% / 54% |
| Furnace Beetle | volcanic | 3 | 3/6/3 |  | Your damage spells deal 1 more damage. | Belongs in a deck with many damage spells. | 50% / 48% |
| Gem Serpent | crystal | 3 | 2/6/4 |  | Steals 1 attack from each creature it hits. | Beats strong attackers in a long fight. | 51% / 50% |
| Geode Crab | crystal | 3 | 3/6/2 |  | When it dies: your other creatures gain a ward. | Let it fall first. The others are safe from the next hit. | 49% / 49% |
| Gourd Golem | autumn | 3 | 2/8/2 | Guard | When it dies: your creatures gain +2 attack. | Protects you, and leaves the others stronger. | 50% / 47% |
| Harbor Pelican | coast | 3 | 2/4/6 | Flying | When played: draw until you have 4 cards. | Play it when your hand is empty. | 50% / 52% |
| Harvest Boar | autumn | 3 | 3/6/4 |  | When played: your last used spell returns to your hand. | Play it after your best spell to use it again. | 49% / 50% |
| Maple Stag | autumn | 3 | 3/6/5 |  | End of round: your other creatures heal 2. | Keeps two strong creatures alive. | 52% / 56% |
| Marsh Snapper | swamp | 3 | 2/7/2 |  | When a creature attacks it: it strikes back. | Put it in front of a fast attacker. | 52% / 52% |
| Mesa Ram | barrens | 3 | 2/5/4 |  | +3 attack in the center lane. | Keep the center lane free for it. | 52% / 52% |
| Hoard Mimic | ruin | 3 | 3/6/3 |  | When played: it copies the attack and health of the creature facing it. | The bigger the creature facing it, the better. | 49% / 45% |
| Ore Crawler | cave | 3 | 3/6/4 |  | When played: destroy your opponent's newest utility card. | Play it after they have paid for something good. | 50% / 48% |
| Pasture Ram | meadow | 3 | 2/8/5 |  | Each time it takes damage: +1 attack. | Put it in front of something weak and let it grow. | 51% / 55% |
| Quartz Ram | crystal | 3 | 3/5/5 |  | When you cast a spell: it gains a ward. | One cheap spell a round keeps it safe. | 49% / 49% |
| Rib Stalker | barrens | 3 | 4/4/5 |  | When it kills a creature: it gains a ward. | Every kill makes it safe for another round. | 51% / 54% |
| Hollow Armor | ruin | 3 | 3/5/2 | Guard, Regenerate |  | Protects you, and has to be killed twice. | 48% / 46% |
| Shelf Tortoise | fungal | 3 | 2/8/1 | Guard | Each time it takes damage: you heal 2. | Takes the blows for you and heals you for them. | 51% / 52% |
| Stalagmite Crab | cave | 3 | 3/6/2 |  | Takes no damage on the round it is played. | Safe to put in front of anything. | 50% / 52% |
| Gill Spider | fungal | 3 | 3/5/5 | Poison | Deals double damage to stunned or poisoned creatures. | Its first attack poisons. The ones after that hit twice as hard. | 52% / 55% |
| Storm Hawk | steppe | 3 | 2/3/8 | Flying | When played: your other creatures have +2 attack this round. | Play it last, on the round you want to win. | 50% / 54% |
| Sun Cobra | desert | 3 | 2/4/6 |  | When played: 3 damage to the creature facing it. | Often kills something the moment you play it. | 51% / 52% |
| Thunder Ram | steppe | 3 | 3/3/6 | Charge, Trample |  | Breaks through a small creature the round you play it. | 48% / 49% |
| Tusk Seal | tundra | 3 | 3/6/1 |  | Stuns what it hits. | What faces it attacks only every other round. | 50% / 50% |
| Woolly Yak | tundra | 3 | 4/5/3 |  | Can't be stunned, chilled or poisoned. | Reliable against decks full of tricks. | 50% / 51% |
| Archive Serpent | ruin | 4 | 3/9/3 |  | When you cast a spell: +2 attack this round. | Save up a few cheap spells for it. | 48% / 51% |
| Elder Bear | forest | 4 | 5/9/4 |  |  | The most attack and health you can get for 4 spirit. | 52% / 60% |
| Fen Croc | swamp | 4 | 5/7/4 |  | Deals double damage to creatures with less health than it. | Beats anything smaller than itself. | 49% / 53% |
| Ledge Gargoyle | ruin | 4 | 3/6/4 | Flying, Sturdy |  | Creatures on the ground can't hurt it. | 47% / 50% |
| Ice Golem | tundra | 4 | 8/10/1 |  | End of round: it loses 3 health. | Huge, but not for long. | 46% / 47% |
| Sandstone Golem | desert | 4 | 4/7/1 |  | Never takes more than 2 damage at once. | Big attacks are wasted on it. | 49% / 53% |
| Field Warden | autumn | 4 | 3/9/2 | Guard | +4 attack while it is your only creature. | Play it when you have lost everything else. | 47% / 45% |
| Star Stag | crystal | 4 | 4/7/7 |  | Enemy spells can't target it. | They have to beat it in a fair fight. | 49% / 55% |
| Tunnel Worm | cave | 4 | 3/6/3 |  | When played: destroy the creature facing it if it has 4 health or less. | Hurt something first, then play the worm. | 50% / 54% |
| Winter Elk | tundra | 4 | 4/6/5 | Trample, Chill |  | Weakens what it hits and runs over what it kills. | 51% / 58% |
| The Pale Scholar | boss | 5 | 3/7/7 | Flying | When you cast a spell: draw a card. | Every spell brings the next one. | 46% / 55% |
| Crystal Golem | crystal | 5 | 4/7/1 |  | End of round: it gains a ward. | Blocks the first hit of every round. | 46% / 60% |
| Great Morel | fungal | 5 | 3/9/1 |  | End of round: your other creatures gain +1 attack and +1 health. | Wins long games when you have other creatures. | 48% / 54% |
| Ember Drake | volcanic | 5 | 3/6/6 | Flying | When played: 2 damage to every enemy creature. | Clears small creatures and stays in the air. | 48% / 63% |
| Lava Golem | volcanic | 5 | 6/9/1 |  | When it dies: 3 damage to every other creature. | Dangerous to kill. Play it alone. | 46% / 55% |
| Plains Bison | steppe | 5 | 4/7/4 |  | Costs 1 less for each creature you have in play. | Fill two lanes first. Then it costs 3. | 50% / 59% |
| Sea Serpent | coast | 5 | 5/8/4 |  | When played: return enemy creatures that cost 2 or less to hand. | Clears the way against a deck of cheap creatures. | 50% / 66% |
| Standing Sentinel | steppe | 5 | 4/10/1 | Guard | End of round: 2 damage to the creature facing it. | Protects you and wears down what stands in front of it. | 46% / 55% |
| Bone Colossus | barrens | 6 | 4/7/1 |  | Costs 1 less for each of your dead creatures. | Cheap once a few of your creatures have died. | 49% / 44% |
| The Harvest Warden | boss | 6 | 5/10/2 |  | When one of your other creatures dies: it goes back to your hand. | You never run out of creatures. | 45% / 60% |
| The Ossuary Walker | boss | 6 | 5/8/4 | Lifelink | When played: your last dead creature returns to an empty lane. | Two creatures for the cost of one. | 47% / 67% |
| The Broodmother | boss | 6 | 5/9/6 |  | End of round: a spiderling with 1 attack and 1 health fills an empty lane. | Fills your side on its own. | 46% / 61% |
| The Tide Mother | boss | 6 | 5/10/3 |  | End of round: the creature facing it goes back to hand. | Nothing stays in front of it for long. | 47% / 67% |
| The Prism Sovereign | boss | 6 | 4/10/2 |  | When you cast a spell: 2 damage to every enemy creature. | Two cheap spells clear the table. | 45% / 66% |
| The Buried Colossus | boss | 6 | 11/14/1 |  | Attacks every other round. | The strongest attack in the game, half the time. | 45% / 54% |
| The Elder Morel | boss | 6 | 5/10/1 |  | End of round: you and your creatures heal 2. | Wears your opponent down in a long game. | 49% / 71% |
| The Hollow Stag | boss | 6 | 5/11/6 |  | Your other creatures have +1 attack and Trample. | Turns two small creatures into a real threat. | 44% / 66% |
| The Iron Warden | boss | 6 | 4/11/1 | Guard, Thorns | End of round: it heals 3. | The best wall in the game. | 48% / 76% |
| The Slime King | boss | 6 | 5/9/2 |  | When it dies: it splits into two slimes with 2 attack and 4 health. | Has to be beaten three times. | 46% / 62% |
| The Storm Sentinel | boss | 6 | 7/7/9 | Swift, Trample |  | Attacks first, and most of the damage goes through. | 48% / 72% |
| Old Snapjaw | boss | 6 | 6/10/5 |  | When it kills a creature: it attacks again. | One weak creature in front of it is not enough. | 46% / 71% |
| The Glacier Heart | boss | 6 | 4/11/1 |  | Enemy creatures have 1 less attack. | Small creatures can hardly hurt you. | 47% / 70% |
| The Cinder Tyrant | boss | 6 | 6/9/5 |  | End of round: your opponent takes 2 damage. | Wins the game by itself if nobody stops it. | 47% / 71% |
| The Deep Wyrm | boss | 6 | 6/8/5 | Flying | When played: 3 damage to every other creature. | Play it when your own side is empty. | 45% / 71% |
| The Hollow King | boss | 7 | 7/11/4 |  | When played: destroy every other creature. | Play it when you are losing. | 48% / 87% |

## Problems

None.
