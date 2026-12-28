# Wick rewards and mistakes

[One kill and three wax drops](weak-kill.wav) · [Ten kills in five seconds](ten-kills.wav) · [Hurt and lose ×5](minus-one-x5.wav) · [Boss payout](boss-payout.wav) · [Build to WICKED and lose it](wicked.wav)

## Step B call map

Pass the current ROM bank in C on every call, including the existing sfx_tick. With the engine’s say_ wrappers, C is filled automatically. Keep music_tick first. AF, DE and HL are scratch. The two new fixed entry points are **sfx_spend** and **sfx_reward**. Both use A. The existing sfx_world IDs stay unchanged.

| Event | What to call |
|---|---|
| Weak or tough kill | sfx_kill or sfx_tough. A = weapon ID 0–15. **B = displayed multiplier − 1**, so ×1 uses 0 and ×9 uses 8. Pass the actual step even after a long gap. |
| Style kill | Call sfx_style after the kill on the same frame. [Sparkle](style-kill.wav) |
| Chain increases | Call sfx_chain_up after the kill. At a word threshold use its sfx_reward ID below. |
| Wax reaches the hero | sfx_world 50 or sfx_bead per drop. Eight rising steps reset after 40 frames. The capped tick is softer. Merge drops arriving together into one call. |
| Full glow, recovered health, healed health | sfx_world 61, sfx_relight, sfx_heal respectively. [Three double pings](gains.wav) |
| Hurt and lose a chain | sfx_world 59, then sfx_chain_lost on the same frame. The buzz starts immediately. The falling pair follows the 13-frame hurt sound. |
| Timeout | sfx_chain_low once near expiry, sfx_chain_lost on expiry. Loss, damage and death all disable the extra drums. |
| Cannot afford, locked or no glow | sfx_world 66 for refusal or locked, 62 for no glow. [Same dull double knock](refused.wav) |
| Ordinary purchase | sfx_spend with A = 0 for small, 1 for medium or 2 for big. The shop chooses the price band. Existing sfx_world 67 defaults to medium. |
| Permanent upgrade | sfx_spend 2, then sfx_world 83 **48 ticks later**. [Bag and flourish](permanent-upgrade.wav) |
| Finisher or last kill | Use sfx_finisher or sfx_last in place of the normal kill. The clear ping is followed by four silent frames and a rising phrase. Play the grade after the phrase, at tick 43. |
| Boss defeated | Play sfx_world 33 for the collapse. At payout after 121 ticks, play sfx_reward 18 once. Its own coin sequence runs for 120 frames. |

[Small bag](bag-small.wav) · [Medium bag](bag-medium.wav) · [Big bag](bag-big.wav). The two variants alternate on each purchase. Hear them back to back in [18-frame](bag-small-pair.wav), [30-frame](bag-medium-pair.wav) and [48-frame](bag-big-pair.wav) pairs.

## sfx_reward

| A | Event |
|---|---|
| 0, 1, 2 | [Combo](combos.wav) paying up to +20, up to +40, or above +40. Use the base reward before the chain multiplier. |
| 3, 4, 5 | [Signature](signatures.wav) for Pin, Match spear, Twin needles, in weapon ID order. |
| 6, 7, 8, 9, 10 | Scissors, Fishhook, Thorn whip, Rocket hammer, Snuffer’s cap. |
| 11 | [NEW](new.wav) on the first unlock. |
| 12, 13, 14, 15, 16 | [WARM, LIT, BURNING, BLAZING, WICKED](style-words.wav) on crossing ×2, ×4, ×6, ×8, ×9. WICKED enables the drum part on the song’s row clock. |
| 17 | [Room-grade stamp and coins](grade.wav), once. |
| 18 | [Boss payout](boss-payout.wav), once. |

On a killing frame, submit the kill first, then the bonus calls. One ring starts immediately over the weapon’s noise. The highest pending reward ID answers six ticks later, ahead of style or chain-up. When there’s no kill, submit just the strongest matching reward. A combo or grade includes its award sound. Skip separate wax calls for those instant credits. Regular airborne drops still use 50 on arrival. Drums use idle noise only. Attack warnings can interrupt any reward.

## What was measured

- PyBoy test ROM, 48 kHz mono, one gain. Kill attacks spanned 1,049–2,341 Hz across nine multiplier steps and twelve songs. Kill and wax pitches were within 11.1 cents of their scale targets.
- In Rootwell the weak ping rose from 1,049 to 1,170 Hz. Its three wax drops reached 1,170, 1,324 and 1,394 Hz. Hurt fell from 495 to 123 Hz. The lost-chain pair fell from 311 to 147 Hz.
- The power-weighted spectral centroid was 2.58 kHz for the weak kill with wax and 1.29 kHz for hurt with chain loss. These measurements describe separation in the renders. Hardware listening and a player recognition test remain unverified.
- Ten kills with 30 wax calls over [Rootwell](rootwell-only.wav) peaked at −4.0 dBFS with −22.9 dBFS RMS. Energy above 6 kHz was 8.6% using a Hann-windowed spectrum. The 15-second WICKED fight peaked at −4.79 dBFS. No clipping.
- All 1,140 reward and double-warning orderings retained both warning voices. All 80 tested kill, combo, chain-step and wax combinations merged into one immediate pitched attack and one reply.

[Combat ladder and mixed fights](../feel/index.md) · [World IDs and priorities](../world/index.md)
