# Wick: the fight plays along with the song

Keep the upbeat, upstart mood of Rootwell’s Deadpan for the first area. The first fight mix clashed. Fit the effects into the music.

So the song is approved, and the effects become part of the band. This beats every older sound doc.

## The rule
**The player's blows are the drums, rewards are the melody's answers, and only danger stands outside the song.**

1. **Strikes are percussion.** Swing, hit, kill and shot are built from the same noise colours as the song's kit, only bigger. When one takes the noise channel it replaces a drum, so it sounds like a drum fill, not a second track. No pitched part in a swing or an ordinary hit.
2. **Rewards are in the chord, not just the key.** The song publishes the chord it's on. A ping takes its next note from that chord, in one register kept free above the lead. Kills in a row climb the chord. Never a note that isn't in it.
3. **Rewards land on the beat, impacts are instant.** The noise of a hit plays on the frame it happens. The ringing ping that follows waits for the next sixteenth (at most 5 frames, usually fewer). Several rewards on one step become one sound: the biggest.
4. **Big moments quote the song.** A finisher, a room cleared, a style rank or a signature combo plays a short piece of this area's own hook, on the beat, in the current chord.
5. **The song makes room.** Lead and bass are never stolen. For a big reward or a hurt, the lead drops a step in volume for a few frames and comes back.
6. **Danger breaks the rules on purpose.** Warnings are immediate, low or harsh, outside the chord and off the reward register. They're the only thing that doesn't fit, which is why you notice. Hurt too.
7. **The fight changes the arrangement.** Calm: tune, bass, light drums. Fight: full kit. Chain x4 up: busier hats. WICKED: everything. Changes start on a bar line.
8. **Same loudness family.** Routine effects sit at the level of the song's drums. Only danger, hurt and finishers rise above.

## What the song gives the effects (music owns it, effects read it)
| Name | Holds |
|---|---|
| `mu_chord` | which chord sounds now, an index into a table of four ping pitches, low to high, in the reward register |
| `mu_step` | frames left until the next sixteenth |
| `mu_bar` | row in the bar, so a phrase can start on a beat |
| `mu_hook` | where this song's four-note hook is, as chord steps, for rule 4 |
| `mu_heat` | 0 to 3, set by the fight; taken up at the next bar |

## The test
- In the scripted fight, every reward note is in the current chord and starts on a sixteenth; every impact starts on its own frame; every warning on its own frame.
- The same fight, old and new, at the same loudness, for a listening comparison.
- A blind listener says the fight and the song sound like one piece, and can still point out every warning.
