# Wick playtest

Tested commit `52e927650fca2ca0e9c54b6447bc97df24cb32e6`, Wick ROM SHA-256 `a5b0394b21a3d87afc3e87bfe7bb628fabc56f038f7cc44a58505ae0d4a44147`. I got through the five rooms, all three waves and the Great Lamp, then out the right door. No permanent lock found. This build predates the jump changes.

**Shared** means the relevant code sits outside the stand-in route and could survive the switch to `knight_run`. **Opening** depends on the five teaching rooms or stand-in rewards. **Browser** applies to any route and is fixed here. Counts describe the specified replays, not player incidence. All line numbers refer to the tested commit before fixes.

## Findings in order of player impact

1. **Short taps disappear between refreshes. High · Browser.** In `arcade.cjs`, press Enter for 50 ms entirely between two slow refreshes. Start was missed in 1/1 trials. The ROM only saw the released state. The same path serves jump and attack. At a simulated 15 Hz, one real second also ran just 750 ms of game time. The page advanced only on animation frames and capped each at 50 ms. It now advances to each input change and allows up to 100 ms per update. The tap opens the menu and 15, 30, 60 and 120 Hz each run 1,000 ms.
   `emulator/index.html:162–166,304–310`

2. **The game can kill you while you read the first two instructions. High · Opening.** Choose Wick and leave the controls alone. In the idle replay health was down to one by frame 350 after the helper's 120-frame boot, zero by 425 and full again by 490. There is no title wait or safe first input. After lighting the lamp, idling through a reboot cost all 58 carried wax and left it with the smoke. Three crawlers are active right beside the spawn. This is a first-run design hazard.
   `knight_rooms.blood:52`, `knight.blood:8480–8486,8564–8603,8765–8769` · [Idle sequence](idle.png)

3. **The alternate layout teaches the wrong buttons, including how to save. High · Shared hint and opening signs.** In `layout`, switch with Start, Right, Start. A slashes under “A JUMP”. In `hint`, follow the arrow over the lamp and Up jumps away. Select actually heals and saves. Both misleading prompts reproduced, and the setting survived reboot. The walls bake in layout 1 and the lamp always draws an up arrow. Layout 2 decodes Select for interaction.
   `knight_rooms.blood:86–89`, `knight.blood:3914–3949,7408–7423` · [Layout](layout.png) · [Lamp](hint.png)

4. **Holding heal as you stop can silently do nothing. High · Shared.** In `heal overlap`, reach the hall with one health and four glow. Hold Down+B for 68 frames, releasing Right partway through. Overlaps of 3 and 6 frames healed to two health. All four longer overlaps tested (7, 9, 12, 15) left health and glow unchanged. At frame seven the tap becomes a heal. A side direction sets B to spent for the entire press, even once stationary. Release and press again to recover.
   `knight.blood:131,4055–4064,4948–4951,4998–5001`

5. **Changing focus can leave Start held or make Enter toggle sound. High · Browser.** Hold Enter, move focus to Mute, release Enter. The ROM retained Start (128) in 1/1 trials. Separately, clicking Mute then pressing Enter unmuted the page in 1/1 real-time trials. The old button exemption discarded keyup too. The fix follows the original key through release and returns focus to play after a pointer click on Mute. Keyboard activation of focused buttons still works.
   `emulator/index.html:291,307–311`

6. **Backtracking loses both unclaimed rewards. High · Opening reward path.** In `loot`, clear the hall, walk back one doorway and immediately return. Both weapons disappeared in 1/1 round trips without taking either. The room stays clear, so the waves cannot pay again. Loading wipes the actor slots. The pair is created only at ambush completion when there is no run offer. Retest separately with real run offers.
   `knight.blood:1574–1581,1640–1649,1708–1717,6992–7007,7022` · [Out and back](loot.png)

7. **A tap during death plays almost a second later. High · Shared.** Die on the first spikes. Tap A for five frames starting at frame 600, varied by −4 to +4. All nine retries were airborne at frame 666 (y 103). With the same release of Right and no A tap the hero stood at y 112. A five-frame Start tap also opened the menu on revival. The vblank routine accumulates presses throughout the death animation, and waking leaves that byte intact. Keep the short combat freeze buffer separate from scene changes.
   `knight.blood:1444–1449,8486–8488,8530–8578,8798–8814` · [Delayed Start](delayed.png)

8. **Loading a bad spot falsely reports success. High · Browser.** Both fault injections in `arcade.cjs` were accepted. Change one byte of the shelf ROM under the same game ID, or corrupt the saved state's first header byte without changing its length. The loader checked length alone and ignored the core's error. New spots include the existing ROM fingerprint. The loader checks that and the core return code. Both cases now report failure. Legacy byte-only spots still lack a ROM identity check.
   `emulator/index.html:135–144,292–298`

9. **The exit appears to send you straight to the small lamp. Medium · Stand-in only.** In `exit`, light the Great Lamp, drop through the platform and keep moving right. In 1/1 finishes the room number went 4 → 0 → 1. The screen was black at the room 0 sample. The stub explicitly loops and places the hero at the right door (x 240 in the sample). There is no further area to test here.
   `knight.blood:1932–1941,2248–2253` · [Exit](exit.png)

10. **Effects trail the action. Medium · Browser.** Each audio callback waited for 4,096 samples. At Chromium's 44.1 kHz this took 92.9 ms, then the first scheduled chunk had another 60 ms lead. The real-time check measured 23.2 ms and 30 ms after the change, with no scheduling gaps in the sampled fight. These are buffer and queue timings, not speaker latency. Pausing stopped new chunks.
    `emulator/index.html:72,152–160`

11. **Releasing X cancels a still-held Space jump. Medium · Browser.** Press X, hold Space, release X. The A bit cleared in 1/1 trials. Both keys wrote a single boolean. Each physical source now counts independently. The ROM kept A (16) until the last release.
    `emulator/index.html:303–311`

12. **Firing out of the left doorway breaks the cache behind the right gate. Medium · Shared.** In `wrap`, face left after the waves and keep firing. One run paid 12 wax from the far right with the gate still shut. The shot's x coordinate went from 1 to 252. The update adds velocity in one byte, then tests the wrapped position. Both edges are open in this 256-pixel room.
    `knight.blood:5097–5126,5350–5370` · [Leftward shots and empty gate](wrap.png)

13. **The sword also reaches through the closed gate. Medium · Shared.** In `gate`, press against the right gate and tap B three times. The cache paid 12 wax in 1/1 trials before lighting the lamp. This is independent of projectile wrapping. The strike checks box overlap with the cache without checking the intervening gate.
    `knight.blood:4776–4796,5314–5324`, `knight_rooms.blood:56` · [Before and after](gate.png)

14. **Choosing a weapon hides your health and gives no comparison. Medium · Shared placeholder UI.** In `pickup`, stand beside the spear, press Start, close, take it and press Start again. Both pauses replaced the totals with just the floor weapon's name and rule. The arrow alone gives no name in play. The early return in status prevents showing both weapons together. A room loader change alone won't replace this page.
    `knight.blood:3784–3802,8194–8207` · [Spear and Pin](pickup.png)

15. **Repeated falls can keep you invulnerable. Low · Shared.** In `held right`, keep walking off the first ledge after a retry. Ten more resets over 450 frames left the same three health. Releasing Right escapes immediately. The spike handler skips damage during immunity but restores the full 75-frame timer on every return.
    `knight.blood:52,8606–8625`

16. **Each spot load adds another animation callback. Low · Browser.** Three consecutive loads added one outstanding loop each. Quick pause/resume could do the same. They shared a timestamp, so this wasted work without multiplying game speed. Resume now starts just one loop and pause and stop cancel it.
    `emulator/index.html:162–166,279–288,293–298`

17. **Touch buttons look pressed after focus loss. Low · Browser.** Blur while holding the direction pad and A+B. Both action buttons stayed visually down in 1/1 trials even though the core released them. Pause now clears the styling and lost capture releases inputs. The same three touches and Right+X+Z each delivered 49 to the ROM. Touch cancel and blur/resume left zero.
    `emulator/index.html:300–315,327–329`

18. **B fails to close the menu. Low · Shared placeholder UI.** In `layout`, a six-frame B tap leaves the page up. Start closes it. The current text lists only Start, while the screen design requires either. The pause loop checks Start alone.
    `knight.blood:8352–8354`, `design/SCREEN.md:34` · [Pause](layout.png)

## Replay

From the repository root, use Blood 0.0.23 and the existing PyBoy environment. Both scripts run serially. The ROM script regenerates the pictures and logs outcomes. Each replay boots normally and uses controller input. Only the battery readout enables cartridge RAM after the last input.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood run
python3 emulator/build.py
nice -n 10 ~/.wick-py/bin/python work/playtest/play.py
# Set NODE_PATH to a node_modules directory containing playwright-core.
# Set CHROME to the Chromium executable to override its default browser.
node -p "require.resolve('playwright-core')"
nice -n 10 node work/playtest/arcade.cjs
```

To reproduce browser failures, pass the packed pre-fix HTML as the last argument. The browser script uses a disposable Chromium profile, the real bundled wasm and a controlled animation clock, then reloads with native animation and audio clocks. Its failing checks on the old file are intentional. The two fault injections affect that profile only.

The first pogo worked at all nine offsets tested. Resting at the small lamp survived a cartridge reboot. The Great Lamp and the 58 wax held when it lit also survived. The additional 12 collected after that checkpoint were unsaved. The three-wave route recorded 1,538 vblank callbacks over 1,544 frames including room loads. I saw no sustained slowdown, persistent tile or colour corruption, fall outside a room or permanent wall trap.

Untested here were the incoming run loader, later areas, the jump patch, hardware key rollover, physical touchscreens, other browser engines and audible output through real speakers. PyBoy ran without sound. Chromium measured Web Audio scheduling, so isolated stuck tones and momentary sprite flicker remain possible.
