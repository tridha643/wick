# Wick: combos and style

> **SCREEN.md beats this file on what is shown during play:** no status bar, no pick-up card, no banners. The systems stay; their readouts live behind Start.

Include hack-and-slash and run-and-gun combos. Reward combos with extra points and coins. FEEL.md decides how each one looks and sounds, LEARN.md how they're met.

## How it works, in three lines
1. **A combo is a short string of moves you already have.** No new buttons, no pauses, no menus.
2. **Land it and its name stamps on screen, with a bonus and a bigger ping.**
3. **Mix it up.** The same combo twice in a row pays half, a third time nothing. A different one brings it back to full.

A move counts when it hits something (a roll counts when it passes through a creature or an attack). The hits may be on different creatures. Each move must land within 45 frames of the last, and freezes don't count. The hero being hurt clears the string. Any weapon can do all of the common ones.

## Hack and slash
| Name | Moves | Pays |
|---|---|---|
| **TRIPLE** | slash, slash, slash | +10 |
| **BEHIND YOU** | roll through, slash its back | +20 |
| **UPPERCUT** | slash, slash, up slash. The up slash sends weak creatures up | +20 |
| **JUGGLE** | hit a body or creature again while it's in the air, 2 times | +30, and +10 for each more |
| **HANGTIME** | 3 air slashes that hit, without landing | +30 |
| **PINBALL** | bounce off 3 things without landing | +40 |

## Run and gun
| Name | Moves | Pays |
|---|---|---|
| **DRIVE-BY** | 3 shots that hit at full running speed | +20 |
| **SKEET** | up slash, then shoot it out of the air | +30 |
| **NO LOOK** | slash one, turn and shoot another behind you within 20 frames | +40 |
| **RAIN** | 3 shots straight down that hit, without landing | +30 |

## Blade and gun
| Name | Moves | Pays |
|---|---|---|
| **ONE TWO BANG** | slash, slash, shoot | +20 |
| **DOUBLE TAP** | shoot, shoot, slash | +20 |
| **DANCE** | roll, slash, shoot, roll | +50 |
| **BOWLING** | one thrown body hits 2 or more | +40 |
| **CURTAIN CALL** | a finisher after 4 different moves in one string | +100 and a flare |

## Out of a dash
A dash counts for as long as he's in it and 16 frames after.
| Name | Moves | Pays |
|---|---|---|
| **SKEWER** | dash, and one slash hits two | +30 |
| **LEAPFROG** | dash, jump, and hit something in the air. Once a leap | +20 |
| **PARTING SHOT** | dash, turn round and shoot what's behind, within 60 frames. Once a dash | +30 |
| **WILDFIRE** | a kill out of one dash, then a kill out of a new one | +50 |

## With somebody in his hands
How he catches and throws is in MOVEMENT.
| Name | Moves | Pays |
|---|---|---|
| **STRIKE** | one throw hits two | +40 |
| **ALLEY OOP** | caught in the air, and the throw hits before he has landed | +50 |

Their word stays over him while its victims die; no other word or number takes its place. FLUNG and BOWLING are as they were.

## One signature for each blade
Shown as a bigger stamp in the weapon's colour. It ends in a special hit that counts as critical.
| Blade | Moves | Special end |
|---|---|---|
| Pin | roll, slash, slash, slash | the last slash crosses through everything in reach |
| Twin needles | 5 stabs, up slash | a spinning burst all round |
| Match spear | poke, throw, roll, poke or fly | a line of fire along the floor |
| Scissors | roll through, slash, slash | snips: weak ones die |
| Fishhook | hook, up slash, shoot | the catch bursts over the rest |
| Thorn whip | slash, up slash, down slash | thorns stay on the floor for 2 seconds |
| Wax fists | hook, hook, uppercut, down slash onto the floor | the landing hits everything close to him |
| Rocket hammer | down slash onto the floor, slash | rings like a bell: stuns within three cells |
| Snuffer's cap | slash, slash, down slash | puts out every weak creature under it |

## Points, coins and style
- **Points:** the bonus is multiplied by the chain, like a kill.
- **Coins:** each new combo in a room also pays 1 wax for every 20 of its bonus, straight into the pouch with its ting.
- **The chain climbs faster:** a kill is half a step, a combo is a full step. The chain is the style meter, so there is only one thing to watch. Its word changes as it grows:
| Chain | x2 | x4 | x6 | x8 | x9 |
|---|---|---|---|---|---|
| Word | WARM | LIT | BURNING | BLAZING | **WICKED** |
At WICKED the music adds its drum layer until the chain ends. His flame always shows his health and nothing else.
- **Room grade:** when a fight room or ambush ends, its best chain word stamps once with coins: LIT 3, BURNING 6, BLAZING 10, WICKED 15. Unhurt doubles it.

## Learning them
- The pause screen has a **combo book**: each combo as a row of little move icons. Undone ones are dithered, with only the first icon showing. Doing one the first time ever stamps **NEW**, pays 10 wax and fills in its row.
- A straw **dummy** hangs in the Crossing from the start. It takes hits, swings, flies up when launched and comes back. The book's combo you looked at last glows on the wall behind it as icons.
- Nothing in the game needs a combo. Fight rooms simply give the pieces: groups for BOWLING, fliers for SKEET, ledges for RAIN.

## Balance
- A full-value combo is worth 1 to 5 weak kills. A player who mixes combos should earn about twice the wax of one who only slashes; measure it with a scripted player.
- A launched creature hangs for 24 frames, can't attack, and falls stunned. Tough ones only hop. Bosses never launch, but their weak parts count for strings.
- Bodies can be hit for 40 frames after the kill. That never delays wax, doors or the last-kill moment by more than 20 frames.
- Combos never change how far the hero can move, so rooms stay proven.

## Building it
Every landed move writes one code into a ring of the last 6, with its frame. After each, one routine compares the ring's end with a table of rows: moves, extra condition, name, bonus, weapon. Longest match wins, and DANCE beats the shorter combos inside it. One match a move. Everything is data, so more combos are only rows. Saved: 30 bits for the book. 23 to 26 are the top half of `run_version`, 27 (STRIKE) is bit 23 of `power_book`, 28 (ALLEY OOP) bit 3 of `run_version`, and 29 (WAX FISTS) the top bit of `run_found`, so old saves still load. `rx_combo_bit` knows them all. Another combo needs a new byte in the save.
