# The card ledger

Written by `tests/balance.gd` (run it with `--balance`); do not edit by hand. What sets each thing apart comes from `data/card_roles.json`; the rules every card must keep are in docs/card_rules.md. "Win %" is, over 10000 simulated matches of random decks between careful players, how often a deck with the card in it won, then how often the player who played it won (the first is the fair measure: a dear card is played late, in games often already won). A card whose decks win more than 6 points away from the average of cards of its cost is flagged (dear cards as a whole win a little less: they are a burden early in a match).

## Keywords

| Keyword | What it does | What sets it apart | Creatures |
|---|---|---|---|
| Guard | Enemies that would hit you attack this creature instead, for 1 less damage. | Takes the player's blows for them, a little softened: a wall for the face. | 8 |
| Swift | Attacks before creatures without Swift. | Attacks before every creature that is not made to go first. | 4 |
| Charge | +2 attack on the round it is played. | Hits hardest on the round it lands, then it is an ordinary body. | 2 |
| Flying | Creatures that can't fly deal only 1 damage to it. | Creatures on the ground can barely hurt it (1 damage). | 16 |
| Trample | Extra damage from a killing hit carries over to your opponent. | The only way extra damage on a creature reaches the player. | 4 |
| Lifelink | You heal for the damage it deals to your opponent. | Turns damage to the rival player into its player's health. | 2 |
| Poison | What it hits takes 1 damage at the end of every round. | Goes on hurting what it hit after the attack is over. | 3 |
| Thorns | Creatures that attack it take 1 damage. | Hurts whatever strikes it, so attacking it costs something. | 3 |
| Sturdy | Takes 1 less damage from attacks. | Takes 1 less from every creature's blow: strong against many small hits. | 2 |
| Chill | What it hits has 2 less attack until the end of next round. | Weakens what it hits for next round, not just now. | 2 |
| Regenerate | The first time it would die, it stays at 1 health. | Survives its first fall at 1 health. | 5 |

## Spell, utility, trap, gear and field cards

| Card | Kind | Cost | What it does | What sets it apart | Family | Win % |
|---|---|---|---|---|---|---|
| Spark | spell | 1 | Deal 2 damage to a creature. | Cheapest real damage to a creature. | dmg (3) | 54% / 53% |
| Venom | spell | 1 | Deal 1 damage to a creature and poison it for 1 more each round. | Small damage that keeps going. |  | 55% / 54% |
| Mend | spell | 1 | Heal one of your creatures by 3. | Heals one of your creatures. |  | 51% / 55% |
| Whetstone | spell | 1 | Give one of your creatures +2 attack for the match. | Cheap lasting attack for one creature. | atk (2) | 52% / 53% |
| Quicken | spell | 0 | Make one of your creatures attack first this round. | Free: lets one creature strike first. |  | 53% / 57% |
| Recall | spell | 0 | Return one of your creatures to your hand, fully healed. | Free: saves a creature by bringing it home healed. |  | 49% / 53% |
| Kindle | utility | 1 | Next round you gain 1 more spirit. Draw a card. | A card now and a spirit next round. |  | 51% / 50% |
| Firebolt | spell | 2 | Deal 4 damage to a creature. | Mid-sized damage to one creature. | dmg (3) | 54% / 54% |
| Dart | spell | 2 | Deal 3 damage to your opponent. | Cheap damage to the player, skipping the board. | face (2) | 48% / 40% |
| Snare | spell | 1 | Stun a creature. It misses its next attack. | Takes one creature's next blow away. |  | 50% / 47% |
| Barkskin | spell | 1 | Give one of your creatures 2 health. | Cheap lasting health for one creature. | hp (2) | 49% / 51% |
| Ward | spell | 1 | Block the next damage one of your creatures would take. | Blocks one hit on one creature. |  | 54% / 54% |
| Tonic | spell | 1 | You heal 4. | Cheap healing for you. | heal_me (2) | 51% / 50% |
| Insight | utility | 1 | Draw 2 cards. | Plain card draw. | draw (2) | 48% / 45% |
| Spike Pit | utility | 1 | Stays in play. Enemy creatures take 1 damage when played. | Lasting damage to each creature the rival plays. |  | 51% / 50% |
| Focus Stone | utility | 0 | Stays in play. Your damage spells deal 1 more damage. | Free: lasting boost to your damage spells. |  | 54% / 53% |
| Cull | spell | 2 | Destroy a creature with 3 health or less. | Cheap kill, but only for small creatures. | kill (3) | 54% / 50% |
| Wither | spell | 1 | Give a creature -2 attack for the match. | Lasting attack loss on a rival creature. |  | 55% / 55% |
| Gust | spell | 3 | Return an enemy creature to its owner's hand. Draw a card. | Tempo: sends a rival creature home and draws. |  | 50% / 49% |
| Fury | spell | 2 | Give one of your creatures +3 attack for the match. | Big lasting attack for one creature. | atk (2) | 48% / 48% |
| Wellspring | utility | 3 | Stays in play. You gain 1 more spirit every round. Draw a card. | Lasting extra spirit every round. |  | 52% / 62% |
| Healing Spring | utility | 2 | Stays in play. Your creatures heal 1 every round. | Lasting healing for all your creatures. |  | 48% / 45% |
| Scholar's Lantern | utility | 2 | Stays in play. Draw 1 more card every round. | Lasting extra card every round. |  | 48% / 43% |
| Bulwark | utility | 1 | Stays in play. You take 1 less damage from every attack. | Lasting less damage to you. |  | 51% / 48% |
| Fireball | spell | 3 | Deal 5 damage to a creature and 1 to those next to it. | Big damage with splash into the lanes beside. |  | 52% / 50% |
| Hailstorm | spell | 3 | Deal 2 damage to every enemy creature. | Board-wide damage to rival creatures. | dmg_all (2) | 49% / 47% |
| Frenzy | spell | 2 | Make one of your creatures attack twice this round. | One creature strikes twice this round. |  | 46% / 46% |
| Banquet | spell | 2 | You heal 6. Draw a card. | Big healing for you, and a card. | heal_me (2) | 49% / 43% |
| Deep Study | utility | 2 | Draw 3 cards. | The most cards one card can draw for spirit alone. | draw (2) | 46% / 39% |
| War Drum | utility | 3 | Stays in play. Your creatures have +1 attack. | Lasting +1 attack for all your creatures. |  | 47% / 54% |
| Banish | spell | 5 | Destroy a creature. | Destroys anything: the dearest answer. | kill (3) | 47% / 54% |
| Meteor | spell | 4 | Deal 4 damage to your opponent. | The biggest damage to the player. | face (2) | 47% / 47% |
| Zap | spell | 1 | Deal 1 damage to a creature. Draw a card. | Tiny damage that replaces itself. |  | 52% / 51% |
| Cleanse | spell | 0 | Cure your creature of poison, stun, chill and lost attack. Heal it by 1. | Free: undoes poison, stun, chill and weakening. |  | 54% / 58% |
| Bargain | utility | 1 | Draw 2 cards. You lose 2 health. | Two cards for 1 spirit and 2 health. | pact (2) | 47% / 42% |
| Spirit Tap | utility | 0 | Deal 2 damage to one of your creatures. Gain 1 spirit. | Trades a creature's health for spirit. |  | 53% / 57% |
| Siphon | spell | 2 | Deal 3 damage to a creature. You heal 2. | Damage to a creature that also heals you. |  | 51% / 49% |
| Rally Cry | spell | 2 | Your creatures have +2 attack this round. | Everyone hits harder this round. |  | 47% / 46% |
| Stoneskin | spell | 2 | Give one of your creatures 6 health. | Big lasting health for one creature. | hp (2) | 50% / 52% |
| Mass Mend | spell | 2 | Heal each of your creatures by 2. | Heals all your creatures a little. |  | 50% / 52% |
| Offering | utility | 1 | Sacrifice one of your creatures. Draw 2 cards and gain 1 spirit. | Trades a creature for cards and spirit. |  | 49% / 48% |
| Dispel | spell | 1 | Destroy enemy traps, their newest utility card and the field. | Clears the rival's traps, newest utility and the field. |  | 48% / 47% |
| Snap Trap | trap | 1 | The next creature your opponent plays takes 2 damage. | Hidden damage to the next creature played. |  | 48% / 47% |
| Vengeance | trap | 1 | When one of your creatures dies, your opponent takes 3 damage. | Hidden damage to the rival when yours falls. |  | 47% / 44% |
| Thorn Mail | gear | 2 | It gains 2 health and has Thorns. | Gear: health and Thorns. |  | 49% / 49% |
| Banner | gear | 1 | It and the creatures next to it have +1 attack. | Gear: attack for it and its neighbors. |  | 54% / 53% |
| Full Moon | field | 1 | Every creature has +1 attack. Draw a card. | Field: everyone hits harder, and a card. |  | 50% / 57% |
| Smite | spell | 4 | Deal 7 damage to a creature. | The biggest single-target damage. | dmg (3) | 49% / 47% |
| Chain Lightning | spell | 3 | Deal 3 damage to a creature, 2 to another and 1 to a third. | Damage spread over three creatures. |  | 51% / 48% |
| Crescendo | spell | 2 | Deal 2 damage to a creature, +2 for each spell you cast earlier this round. | Damage that grows with spells cast before it. |  | 50% / 47% |
| Execute | spell | 3 | Destroy a creature with 6 health or less. | Kills mid-sized creatures. | kill (3) | 49% / 48% |
| Plague | spell | 3 | Deal 1 damage to every enemy creature and poison them all. | Poisons the whole rival board. |  | 52% / 48% |
| Soul Pact | utility | 1 | Draw 3 cards. You lose 4 health. | Three cards for 1 spirit and 4 health. | pact (2) | 46% / 41% |
| Overcharge | utility | 0 | Gain 2 spirit and draw a card. Next round you gain 2 less. | Spirit now, less next round. |  | 55% / 57% |
| Bone Altar | utility | 2 | Stays in play. Losing a creature deals 1 damage to your opponent. | Each of your falls hurts the rival. |  | 47% / 45% |
| Toll Gate | utility | 1 | Stays in play. Your opponent's spell, trap, gear and field cards cost 1 more. | Makes the rival's non-creature cards dearer. |  | 51% / 49% |
| Pitfall | trap | 1 | The next creature to hit you directly takes 2 damage and is stunned. | Hidden punishment for hitting you directly. |  | 56% / 54% |
| Twin Fang | gear | 1 | Each time it attacks, your opponent also takes 1 damage. | Gear: chip damage to the player on every attack. |  | 48% / 48% |
| Drought | field | 1 | Nothing can heal, neither creatures nor players. | Field: nobody heals. |  | 48% / 36% |
| Frost Nova | spell | 4 | Stun every enemy creature. | Stuns the whole rival board for a round. |  | 48% / 32% |
| Armory | utility | 2 | Stays in play. Creatures you play start with a ward. | Lasting ward on every creature you play. |  | 48% / 46% |
| Hush | trap | 1 | The next spell your opponent casts does nothing. | Hidden counter to the next spell. |  | 51% / 49% |
| Lifeline | gear | 1 | It has Regenerate: the first time it would die, it stays at 1 health. | Gear: Regenerate. |  | 49% / 47% |
| Fog | field | 2 | Spell cards cannot target creatures. | Field: no spell can pick a creature. |  | 48% / 43% |
| Inferno | spell | 6 | Deal 4 damage to every enemy creature. | The biggest board-wide damage. | dmg_all (2) | 47% / 63% |
| Second Wind | spell | 1 | Return your most recently killed creature to your hand. | Brings your last fallen creature back to hand. |  | 50% / 49% |
| Adrenaline | spell | 1 | Give one of your creatures +3 attack this round. | Big attack for one creature, this round only. |  | 51% / 51% |
| Wild Growth | spell | 1 | Give one of your creatures +1 attack and +1 health. | Cheap lasting attack and health together. | grow (2) | 52% / 54% |
| Overgrowth | spell | 4 | Give one of your creatures +3 attack and +3 health. | Big lasting attack and health together. | grow (2) | 48% / 65% |
| Verdant Surge | spell | 2 | Each of your creatures gains +1 attack and +1 health. | Lasting +1/+1 for your whole board. |  | 52% / 55% |
| Hallowed Lane | utility | 2 | Your creature in this lane has +1 attack and takes 1 less damage. | Makes one of your lanes stronger for good. |  | 54% / 57% |
| Summoning Circle | utility | 2 | The next creature you play has +2 attack and +2 health. | Boosts the next creature you play. |  | 51% / 50% |
| Totem of Vigor | utility | 2 | Stays in play. Creatures you play start with +2 health. | Lasting extra health on every creature you play. |  | 48% / 48% |
| Kindred Fury | spell | 1 | Give a creature +1 attack for each creature you have. | One creature carries the strength of your whole side for the match: better with a full board. |  | 50% / 53% |
| Pack Unity | spell | 2 | If you have 3 creatures, they have +2 attack and +2 health this round. | A stronger, tougher side for one round, but only with all three lanes filled. |  | 50% / 74% |
| Blood Price | spell | 0 | Your creature loses 2 health and deals 2 damage to the one facing it. | Free: your creature pays health to hit the one facing it. |  | 54% / 59% |
| Last Charge | spell | 1 | Sacrifice a creature. The one facing it takes its health as damage. | Your creature falls to hit the one facing it with its health. |  | 51% / 50% |
| Meditate | utility | 1 | Your creature loses all attack. Draw a card for each point, up to 3. | Trades a creature's attack for cards. |  | 49% / 41% |
| Shield Wall | spell | 1 | Your creature skips its next attack. Your others gain a ward. | One creature rests so the others get wards. |  | 52% / 63% |
| Devour | spell | 2 | Sacrifice a creature. Your strongest gains its attack and health. | Merges a creature into your strongest. |  | 50% / 62% |
| Bone Armor | spell | 1 | Your creature loses 2 health. It and the allies next to it gain a ward. | Your creature pays health for wards on it and beside it. |  | 52% / 60% |
| Life for Life | spell | 1 | Sacrifice your creature. You heal by the health it had. Draw a card. | Turns a creature into healing and a card. |  | 47% / 41% |
| Blood Rite | spell | 0 | You lose 2 health. Give one of your creatures +3 attack this round. | Free: you pay health for a big attack this round. |  | 54% / 59% |
| Overexert | spell | 1 | Your creature attacks twice this round, then skips its next attack. | Cheap double strike that tires the creature after. |  | 49% / 45% |
| Bog Trap | trap | 1 | The next creature your opponent plays is stunned. | Hidden stun for the next creature played. |  | 51% / 50% |
| Counter Charm | trap | 1 | The next utility card your opponent plays does nothing. | Hidden counter to the next utility card. |  | 49% / 45% |
| Sidestep | spell | 0 | Move your creature one lane over, swapping places if needed. | Free: moves your creature to another lane. |  | 53% / 56% |
| Shove | spell | 1 | Move an enemy creature one lane over, swapping places if needed. | Moves a rival creature to another lane. |  | 51% / 51% |
| Tidal Wave | spell | 3 | Return all enemy creatures with 3 health or less to hand. | Sends every small rival creature home. |  | 47% / 42% |
| Mirror Image | spell | 2 | Copy your creature into an empty lane. The copy has 1 health. | Copies your creature as a fragile double. |  | 52% / 48% |
| Doppelganger | spell | 4 | Copy an enemy creature into your empty lane at half health. | Steals a copy of a rival creature. |  | 48% / 32% |
| Steal Strength | spell | 2 | An enemy creature loses 2 attack this round. Yours facing it gains 2. | Moves attack from their creature to yours for the round. |  | 48% / 42% |
| Silence | spell | 1 | A creature loses its keywords and its text for the match. | Strips keywords and ability for good. |  | 51% / 45% |
| Weary | spell | 2 | An enemy creature misses its next two attacks. | Takes two blows away from one creature. |  | 50% / 44% |
| Disarm | spell | 1 | An enemy creature has 2 less attack and attacks last this round. | An enemy creature hits for 2 less this round, after everybody else. |  | 52% / 46% |
| Provoke | spell | 1 | Give one of your creatures Guard this round and 2 health. | Guard this round, and lasting health. |  | 51% / 49% |
| Take Wing | spell | 0 | Give one of your creatures Flying this round. | Free: Flying this round. |  | 53% / 56% |
| Vampiric Kiss | spell | 1 | Give one of your creatures Lifelink this round. | Lifelink this round. |  | 47% / 48% |
| Stampede | spell | 2 | Your creatures gain Trample and +1 attack this round. | Your whole board tramples this round. |  | 45% / 46% |
| Hex | spell | 3 | An enemy creature loses its keywords and its text, and has 1 attack. | Strips a creature and drops its attack to 1. |  | 51% / 42% |
| Shatter | spell | 1 | Remove a creature's buffs and gear. Deal 1 damage to it. | Takes away everything a creature has gained. |  | 53% / 52% |
| Earthquake | spell | 3 | Deal 3 damage to every creature without Flying, including yours. | Big damage to every ground creature, both sides. |  | 51% / 38% |
| Rummage | utility | 1 | Discard a card from your hand. Draw 2 cards. | Swaps a card you don't need for two others. |  | 51% / 48% |
| Kindred Call | utility | 1 | Draw a creature card, or any card if you have none left. | Finds a creature when your hand is all spells. |  | 48% / 41% |
| Arcane Search | utility | 1 | Draw a spell or utility card, or any card if you have none left. | Searches for a spell or utility card. |  | 47% / 44% |
| Exhume | spell | 4 | Choose one of your dead creatures. It returns to an empty lane, at half health. | Brings back the dead creature you choose. |  | 47% / 41% |
| Return to Earth | utility | 1 | Shuffle your dead creatures back into your deck. Draw a card. | Shuffles your fallen creatures back into the deck. |  | 47% / 48% |
| Gather the Fallen | utility | 2 | Draw a card for each of your creatures that has died, up to 4. | Draws for each creature of yours that has fallen. |  | 48% / 43% |
| Arcane Echo | utility | 1 | Draw a card, and 1 more for each spell you cast earlier this round. | Draws more the more spells you cast before it. |  | 47% / 45% |
| Momentum | utility | 1 | Gain 1 spirit, and 1 more for each spell you cast earlier this round. | Spirit that grows with spells cast before it. |  | 48% / 50% |
| Royal Decree | spell | 1 | No creature attacks this round, yours or theirs. | Stops the fighting for one round, for both sides. |  | 50% / 29% |
| Heirloom | gear | 1 | When it dies: draw 2 cards. | Turns the creature you expect to lose into two cards. |  | 48% / 47% |
| Prism Burst | spell | 2 | Deal 1 damage to a creature, +1 for each creature you have in play. | Cheap damage that grows with your board: weak alone, strong with three creatures. |  | 52% / 51% |
| Ossuary Bell | utility | 2 | Stays in play. When one of your creatures dies, gain 1 spirit. | Each of your falls gives you spirit. |  | 52% / 55% |
| Feather Cloak | gear | 1 | It has Flying. | Gear: Flying for the match. |  | 52% / 52% |
| War Harness | gear | 2 | It has Trample and +1 attack. | Gear: Trample and +1 attack for the match. |  | 49% / 48% |
| Blood Charm | gear | 1 | It has Lifelink and +1 attack. | Gear: Lifelink for the match. |  | 51% / 52% |
| Tower Shield | gear | 2 | It has Guard and +2 health. | Gear: Guard and health for the match. |  | 48% / 44% |
| Thunderstorm | field | 1 | At the end of each round for 4 rounds, every creature takes 1 damage. | Field: every creature takes 1 each round, for four rounds. |  | 52% / 43% |
| Blood Moon | field | 2 | Every creature has Lifelink. | Field: every creature has Lifelink. |  | 46% / 56% |

## Creatures

Every one does something no other does. They are the same at every rarity. The numbers are attack, health and speed.

| Creature | Zone | Cost | Atk/Hp/Spd | Keywords | On the card | Good for | Win % |
|---|---|---|---|---|---|---|---|
| Bone Beetle | barrens | 1 | 1/2/4 |  | When an ally dies: +1 attack and +1 health. | Play it before you start trading creatures. | 49% / 43% |
| Bramble Hen | meadow | 1 | 1/4/6 | Guard |  | Cheap protection when you have an empty lane. | 50% / 47% |
| Burrow Fox | meadow | 1 | 1/3/7 |  | When played: draw a card. | Always useful: you get a new card for it. | 49% / 44% |
| Capling | forest | 1 | 1/2/2 |  | End of round: +1 attack and +1 health. | Play it early in an empty lane, and protect it. | 51% / 48% |
| Clay Basker | barrens | 1 | 1/2/6 | Regenerate | +2 attack while it is damaged. | Hits for 3 once something has hurt it, and has to be killed twice. | 55% / 55% |
| Dew Slime | meadow | 1 | 2/2/3 | Regenerate |  | Has to be killed twice, and hits harder than most for 1 spirit. | 53% / 52% |
| Gloom Bat | forest | 1 | 1/2/8 | Flying, Lifelink |  | Heals you a little every round in an empty lane. | 50% / 49% |
| Lantern Capling | fungal | 1 | 1/4/2 |  | End of round: you heal 1. | A little health every round for a very long time. | 51% / 47% |
| Honey Beetle | meadow | 1 | 1/3/5 |  | When played: you heal 3. | Buys you time when you are behind. | 52% / 53% |
| Leaf Hare | autumn | 1 | 3/1/7 |  | Always attacks your opponent. | Slips past big creatures. Good for the last few points of damage. | 51% / 49% |
| Meadow Hopper | meadow | 1 | 2/2/9 | Swift |  | Attacks before almost anything. Finish off weak creatures with it. | 51% / 52% |
| Mire Slime | swamp | 1 | 2/1/5 | Regenerate |  | Has to be killed twice. | 53% / 53% |
| Mud Eel | swamp | 1 | 1/3/7 |  | Each time it takes damage: your opponent takes 1. | Your opponent pays for every attack on it. | 50% / 48% |
| Burrow Pup | steppe | 1 | 2/2/6 |  | Allies next to it attack first. | Put it beside something slow and strong. | 52% / 52% |
| Prism Moth | crystal | 1 | 1/1/7 | Flying | When played: allies next to it gain a ward. | Play it between two creatures. | 53% / 51% |
| Puff Moth | fungal | 1 | 0/3/7 | Flying | The creature facing it has 2 less attack. | Put it in front of their best attacker. | 51% / 48% |
| Reef Jelly | coast | 1 | 1/3/4 |  | Poisons creatures that attack it. | Put it in front of something with a lot of health. | 53% / 51% |
| Salt Gull | coast | 1 | 1/1/6 | Flying | When played: steal 1 spirit from your opponent. | Play it when your opponent is saving up. | 54% / 53% |
| Sand Skink | desert | 1 | 2/1/8 |  | When it dies: draw a card. | Trade it for something. You get a card back. | 50% / 47% |
| Shore Seal | coast | 1 | 1/4/2 |  | Allies next to it take 1 less damage. | Put it in the center between two creatures. | 52% / 50% |
| Snow Hare | tundra | 1 | 2/1/5 |  | Starts with a ward. | Survives the first hit, however hard. | 52% / 52% |
| Snowcap Penguin | tundra | 1 | 2/2/5 |  | When played: draw your other Snowcap Penguin. | Put two in your deck. One brings the other. | 49% / 45% |
| Spore Slime | fungal | 1 | 1/1/3 |  | When it dies: poison every enemy creature. | Let it die when your opponent has three creatures. | 53% / 51% |
| Steppe Runner | steppe | 1 | 2/1/7 | Charge |  | Hits for 4 the round you play it. | 52% / 52% |
| Tide Crab | coast | 1 | 2/3/3 |  | When played: move the creature facing it one lane over. | Gets a big creature out of the way. | 52% / 52% |
| Tidepool Snail | coast | 1 | 1/3/1 | Sturdy |  | Small attacks hardly hurt it. | 49% / 45% |
| Acorn Squirrel | autumn | 2 | 1/4/6 |  | End of round: you gain 1 spirit. | Play it early and protect it. Your big cards come sooner. | 53% / 54% |
| Ash Hound | volcanic | 2 | 5/2/5 |  |  | The most attack you can get for 2 spirit. It won't last long. | 51% / 49% |
| Bark Stumpkin | forest | 2 | 1/6/1 | Regenerate | End of round: it gains 1 health. | Blocks a big creature for most of the game. | 50% / 50% |
| Pale Newt | cave | 2 | 2/4/6 |  | End of round: it heals 1. | Shrugs off small attacks. | 51% / 49% |
| Bog Toad | swamp | 2 | 2/4/3 |  | When played: swallow the creature facing it if it costs 2 or less, until the toad dies. | Takes a small creature away for as long as the toad lives. | 50% / 49% |
| Candle Wisp | ruin | 2 | 3/1/7 |  | When it dies for the first time: it goes back to your hand. | Two creatures for the price of one, a round apart. | 48% / 43% |
| Carrion Bird | barrens | 2 | 0/3/6 | Flying | +1 attack for each of your dead creatures. | Weak early, very strong late. | 53% / 54% |
| Cave Bat | cave | 2 | 2/2/7 | Flying | Attacks the weakest enemy creature, in any lane. | Finishes off hurt creatures wherever they are. | 52% / 51% |
| Cinder Imp | volcanic | 2 | 2/4/7 |  | When played: 2 damage to your opponent. | Damage nobody can block. | 53% / 52% |
| Clover Stag | meadow | 2 | 1/5/5 |  | Allies next to it have +1 attack and +1 health. | Play it in the center, so that it helps two creatures. | 51% / 54% |
| Dune Scorpion | desert | 2 | 2/4/7 | Poison |  | Wears down even the biggest creature over a few rounds. | 53% / 53% |
| Dune Strider | desert | 2 | 2/2/6 |  | Attacks twice each round. | Anything that adds attack counts double on it. | 52% / 52% |
| Dust Devil | steppe | 2 | 5/3/9 |  | End of round: it goes back to your hand. | 5 damage every round, as long as you can pay for it. | 46% / 43% |
| Dust Jackal | desert | 2 | 1/3/7 |  | +2 attack for each other creature you have in play. | Weak alone. Strong with two others. | 53% / 56% |
| Russet Owl | autumn | 2 | 1/4/7 | Flying | Deals 2 more damage to your opponent. | Hits hard in an empty lane, hardly at all in a full one. | 52% / 50% |
| Ember Salamander | volcanic | 2 | 4/5/5 |  | Sleeps through the round it is played. | Strong for its cost, if you can wait a round. | 50% / 47% |
| Glimmer Wisp | crystal | 2 | 2/3/6 |  | Your first spell each round costs 1 less. | Pays for itself after two spells. | 49% / 46% |
| Deep Slime | cave | 2 | 1/3/3 |  | When it dies: you gain 2 spirit. | Pays for your next big card. | 51% / 45% |
| Grass Viper | steppe | 2 | 1/4/8 | Swift, Poison |  | Poisons before the other creature can attack. | 49% / 47% |
| Hollow Owl | forest | 2 | 2/2/7 | Flying | When it hits your opponent: draw a card. | Put it in an empty lane. | 49% / 46% |
| Lantern Jelly | swamp | 2 | 0/5/5 |  | End of round: 1 damage to every enemy creature. | Wears down many small creatures at once. | 49% / 45% |
| Cackle Hound | barrens | 2 | 2/3/7 |  | When an ally dies: your opponent takes 2 damage. | Makes every trade hurt your opponent. | 51% / 47% |
| Magma Slime | volcanic | 2 | 2/3/3 |  | When it dies: 3 damage to the creature facing it. | Usually takes its killer with it. | 50% / 47% |
| Moss Wolf | forest | 2 | 3/3/5 |  | When it kills a creature for the first time: +2 attack and +2 health. | Feed it something weak early. | 51% / 52% |
| Mycelid | fungal | 2 | 2/4/4 |  | When played: the creature facing it loses 2 attack. | Makes a strong attacker weak for the whole match. | 50% / 50% |
| Prickle Walker | desert | 2 | 2/5/1 | Thorns |  | Good against many weak or double attacks. | 51% / 51% |
| Reed Heron | swamp | 2 | 2/3/5 | Flying | What it hits dies if it has 2 health or less left. | Finishes creatures that others have hurt. | 55% / 58% |
| Rime Wisp | tundra | 2 | 1/4/6 |  | When played: chill every enemy creature. | Makes a whole round of attacks weaker. | 51% / 51% |
| Veil Toad | fungal | 2 | 2/4/3 |  | When it dies: stun every enemy creature. | Buys you a whole round when it falls. | 51% / 50% |
| Shard Lizard | crystal | 2 | 1/5/7 |  | End of round: +1 attack. | Hits harder every round it lives. | 51% / 49% |
| Soot Bat | volcanic | 2 | 2/2/8 | Flying | When played: destroy your opponent's traps. | Play it before your best creature. | 51% / 47% |
| Surf Otter | coast | 2 | 3/2/8 |  | Its attacks ignore wards, Sturdy and Flying. | The answer to creatures that are hard to hurt. | 51% / 52% |
| Tar Slime | barrens | 2 | 2/5/1 |  | Stuns creatures that attack it. | Makes a big attacker miss every other round. | 53% / 53% |
| Thistle Boar | meadow | 2 | 3/4/5 | Trample |  | Put it in front of something small. The extra damage goes through. | 50% / 51% |
| Bramble Fox | autumn | 2 | 3/3/7 |  | Creatures that attack it lose 1 attack. | Wears down a creature that stays in front of it. | 53% / 53% |
| Thorn Spider | forest | 2 | 2/4/5 |  | When played: stun the creature facing it. | Stops a big attack for one round. | 51% / 50% |
| Vault Scarab | ruin | 2 | 1/4/4 |  | End of round: draw a card. | A card every round, as long as it lives. | 46% / 39% |
| Bloom Shambler | swamp | 3 | 2/5/1 |  | When played: attacks every enemy creature at once. | Play it when all three enemy lanes are full. | 51% / 52% |
| Dome Tortoise | desert | 3 | 2/10/1 | Guard | Enemy spells can only target this creature. | Keeps your best creature safe from spells. | 50% / 49% |
| Fern Raptor | forest | 3 | 3/3/7 |  | Attacks twice on the round it is played. | Save it for an empty lane or a hurt creature. | 50% / 51% |
| Frost Lynx | tundra | 3 | 3/3/7 | Swift, Chill |  | Attacks first, and what it hits is weaker right away. | 51% / 53% |
| Furnace Beetle | volcanic | 3 | 3/6/3 |  | Your damage spells deal 1 more damage. | Belongs in a deck with many damage spells. | 47% / 47% |
| Gem Serpent | crystal | 3 | 2/6/4 |  | Steals 1 attack from each creature it hits. | Beats strong attackers in a long fight. | 52% / 52% |
| Geode Crab | crystal | 3 | 3/6/2 |  | When it dies: your other creatures gain a ward. | Let it fall first. The others are safe from the next hit. | 50% / 50% |
| Gourd Golem | autumn | 3 | 2/7/2 | Guard | When it dies: your creatures gain +2 attack. | Protects you, and leaves the others stronger. | 46% / 43% |
| Harbor Pelican | coast | 3 | 2/4/6 | Flying | When played: draw until you have 3 cards. | Play it last, once the rest of your hand is on the table. | 48% / 46% |
| Harvest Boar | autumn | 3 | 3/6/4 |  | When played: your last used spell returns to your hand. | Play it after your best spell to use it again. | 50% / 48% |
| Maple Stag | autumn | 3 | 3/5/4 |  | End of round: your other creatures heal 2. | Keeps two strong creatures alive. | 48% / 47% |
| Marsh Snapper | swamp | 3 | 2/7/2 | Thorns |  | A tough body that hurts whatever attacks it. | 49% / 49% |
| Mesa Ram | barrens | 3 | 2/5/4 |  | +3 attack in the center lane. | Keep the center lane free for it. | 48% / 47% |
| Hoard Mimic | ruin | 3 | 3/6/3 |  | When played: it copies the attack and health of the creature facing it. | The bigger the creature facing it, the better. | 48% / 44% |
| Ore Crawler | cave | 3 | 3/6/4 |  | When played: destroy your opponent's newest utility card. | Play it after they have paid for something good. | 49% / 51% |
| Pasture Ram | meadow | 3 | 2/7/5 |  | Each time it takes damage: +1 attack. | Put it in front of something weak and let it grow. | 49% / 49% |
| Quartz Ram | crystal | 3 | 3/5/5 |  | When you cast a spell: it gains a ward. | One cheap spell a round keeps it safe. | 51% / 52% |
| Rib Stalker | barrens | 3 | 4/4/5 |  | When it kills a creature: it gains a ward. | Every kill makes it safe for another round. | 51% / 54% |
| Hollow Armor | ruin | 3 | 3/5/2 | Guard, Regenerate |  | Protects you, and has to be killed twice. | 47% / 45% |
| Shelf Tortoise | fungal | 3 | 2/6/1 | Guard | Each time it takes damage: you heal 1. | Takes the blows for you and heals you for them. | 46% / 40% |
| Stalagmite Crab | cave | 3 | 3/6/2 |  | Takes no damage on the round it is played. | Safe to put in front of anything. | 50% / 51% |
| Gill Spider | fungal | 3 | 3/5/5 | Poison | Deals double damage to stunned or poisoned creatures. | Its first attack poisons. The ones after that hit twice as hard. | 51% / 52% |
| Storm Hawk | steppe | 3 | 2/3/8 | Flying | When played: your other creatures have +2 attack this round. | Play it last, on the round you want to win. | 52% / 55% |
| Sun Cobra | desert | 3 | 2/4/6 |  | When played: 3 damage to the creature facing it. | Often kills something the moment you play it. | 49% / 52% |
| Thunder Ram | steppe | 3 | 3/3/6 | Charge, Trample |  | Breaks through a small creature the round you play it. | 46% / 46% |
| Tusk Seal | tundra | 3 | 3/6/1 |  | Stuns what it hits. | What faces it attacks only every other round. | 50% / 49% |
| Woolly Yak | tundra | 3 | 4/5/3 |  | Can't be stunned, chilled or poisoned. | Reliable against decks full of tricks. | 50% / 52% |
| Archive Serpent | ruin | 4 | 3/9/3 |  | When you cast a spell: +2 attack this round. | Save up a few cheap spells for it. | 48% / 48% |
| Elder Bear | forest | 4 | 5/9/4 |  |  | The most attack and health you can get for 4 spirit. | 51% / 60% |
| Fen Croc | swamp | 4 | 5/6/4 |  | Deals double damage to creatures with less health than it. | Beats anything smaller than itself. | 49% / 52% |
| Ledge Gargoyle | ruin | 4 | 3/6/4 | Flying, Sturdy |  | Creatures on the ground can't hurt it. | 51% / 55% |
| Ice Golem | tundra | 4 | 8/10/1 |  | End of round: it loses 3 health. | Huge, but not for long. | 46% / 44% |
| Sandstone Golem | desert | 4 | 4/7/1 |  | Never takes more than 2 damage at once. | Big attacks are wasted on it. | 49% / 53% |
| Field Warden | autumn | 4 | 3/9/2 | Guard | +4 attack while it is your only creature. | Play it when you have lost everything else. | 50% / 51% |
| Star Stag | crystal | 4 | 4/7/7 |  | Enemy spells can't target it. | They have to beat it in a fair fight. | 52% / 60% |
| Tunnel Worm | cave | 4 | 3/5/3 |  | When played: destroy the creature facing it if it has 4 health or less. | Hurt something first, then play the worm. | 47% / 45% |
| Winter Elk | tundra | 4 | 4/6/5 | Trample, Chill |  | Weakens what it hits and runs over what it kills. | 50% / 59% |
| The Pale Scholar | boss | 5 | 3/7/7 | Flying | When you cast a spell: draw a card. | Every spell brings the next one. | 47% / 57% |
| Crystal Golem | crystal | 5 | 4/7/1 |  | End of round: it gains a ward. | Blocks the first hit of every round. | 47% / 59% |
| Great Morel | fungal | 5 | 3/9/1 |  | End of round: your other creatures gain +1 attack and +1 health. | Wins long games when you have other creatures. | 46% / 55% |
| Ember Drake | volcanic | 5 | 3/6/6 | Flying | When played: 2 damage to every enemy creature. | Clears small creatures and stays in the air. | 50% / 64% |
| Lava Golem | volcanic | 5 | 6/9/1 |  | When it dies: 3 damage to every other creature. | Dangerous to kill. Play it alone. | 47% / 61% |
| Plains Bison | steppe | 5 | 4/6/4 |  | Costs 1 less for each creature you have in play. | Fill two lanes first. Then it costs 3. | 48% / 56% |
| Sea Serpent | coast | 5 | 5/8/4 |  | When played: return enemy creatures that cost 2 or less to hand. | Clears the way against a deck of cheap creatures. | 49% / 67% |
| Standing Sentinel | steppe | 5 | 4/10/1 | Guard | End of round: 2 damage to the creature facing it. | Protects you and wears down what stands in front of it. | 46% / 50% |
| Bone Colossus | barrens | 6 | 4/6/1 |  | Costs 1 less for each of your dead creatures. | Cheap once a few of your creatures have died. | 50% / 47% |
| The Harvest Warden | boss | 6 | 5/10/2 |  | When one of your other creatures dies: it goes back to your hand. | You never run out of creatures. | 45% / 64% |
| The Ossuary Walker | boss | 6 | 5/8/4 | Lifelink | When played: your last dead creature returns to an empty lane. | Two creatures for the cost of one. | 47% / 67% |
| The Broodmother | boss | 6 | 5/9/6 |  | End of round: a spiderling with 1 attack and 1 health fills an empty lane. | Fills your side on its own. | 48% / 73% |
| The Tide Mother | boss | 6 | 5/10/3 |  | End of round: the creature facing it goes back to hand. | Nothing stays in front of it for long. | 46% / 74% |
| The Prism Sovereign | boss | 6 | 4/10/2 |  | When you cast a spell: 2 damage to every enemy creature. | Two cheap spells clear the table. | 47% / 66% |
| The Buried Colossus | boss | 6 | 11/14/1 |  | Attacks every other round. | The strongest attack in the game, half the time. | 46% / 66% |
| The Elder Morel | boss | 6 | 5/10/1 |  | End of round: you and your creatures heal 2. | Wears your opponent down in a long game. | 47% / 75% |
| The Hollow Stag | boss | 6 | 5/11/6 |  | Your other creatures have +1 attack and Trample. | Turns two small creatures into a real threat. | 49% / 77% |
| The Iron Warden | boss | 6 | 4/11/1 | Guard, Thorns | End of round: it heals 3. | The best wall in the game. | 47% / 78% |
| The Slime King | boss | 6 | 5/9/2 |  | When it dies: it splits into two slimes with 2 attack and 4 health. | Has to be beaten three times. | 44% / 61% |
| The Storm Sentinel | boss | 6 | 7/7/9 | Swift, Trample |  | Attacks first, and most of the damage goes through. | 48% / 70% |
| Old Snapjaw | boss | 6 | 6/10/5 |  | When it kills a creature: it attacks again. | One weak creature in front of it is not enough. | 46% / 78% |
| The Glacier Heart | boss | 6 | 4/11/1 |  | Enemy creatures have 1 less attack. | Small creatures can hardly hurt you. | 46% / 62% |
| The Cinder Tyrant | boss | 6 | 6/9/5 |  | End of round: your opponent takes 2 damage. | Wins the game by itself if nobody stops it. | 45% / 70% |
| The Deep Wyrm | boss | 6 | 6/8/5 | Flying | When played: 3 damage to every other creature. | Play it when your own side is empty. | 48% / 72% |
| The Hollow King | boss | 7 | 7/11/4 |  | When played: destroy every other creature. | Play it when you are losing. | 48% / 86% |

## Problems

None.
