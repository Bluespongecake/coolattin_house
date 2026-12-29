# Explorer: collision, controls, speed

Code: /Users/maxmccormack/Library/Caches/coollattin-w-game (viewer/, work/shot.mjs, work/clip_test.mjs).

**State: not finally signed off.** Testing stopped on 29 Dec when the owner asked for the graphics chip to be left alone. See "Still to run". Two small edits made after that are built but have never been run.

## What was wrong
- Walking and flying passed through walls, doors, stairs, trees and terrain, most of all at low frame rates and at sprint.
- The near plane showed the inside of walls. The orbit camera went under the ground and into the building.
- Doors turned about their middles, because file compression moves each leaf's origin to its centre.
- Everything was drawn at full screen resolution.

## What changed
- Walking: a solid body 0.4 m wide, eye at 1.65 m, moved in steps of 6 cm or less whatever the frame rate. Steps up to 0.42 m. Will not walk off a drop over 0.6 m, unless stranded with no other way off. Goes back to the last good place if ever embedded.
- Flying is solid too. The orbit camera stops at the first obstacle.
- Doors hinge on their edge, open away from the walker, and stop or push instead of trapping.
- Hidden layers do not collide; visible ones do.
- Resolution: 720p by default, 1080p or Full in the panel, remembered. Text stays sharp. Adaptive quality only goes below the setting.
- Static geometry is merged by layer and material. Shadows redraw less often.
- Climbing is smoother: mean frame-to-frame change in rise 9.1 to 4.4 mm walking, 12.9 to 5.4 mm running.
- "Show unverified (red)": red floor and walls, pins, minimap, clickable list. Works with no file.
- If the graphics chip drops the view, a message offers a reload (**never run**).

## Collision test
`node work/clip_test.mjs [shard|all] [seed]`: 10 shards, about 1 minute each, three at once, exit 1 on any fault. It checks against its own copy of the triangles.

| Shard, seed 1 | Original viewer | New viewer |
|---|---|---|
| rooms1 | 616 through, 1565 inside something, 933 see-through, 179 below ground | none |
| rooms2 | 696 through, 3823 inside, 966 see-through | none |
| doors | 1199 through, 2099 inside, 2373 see-through, 347 below ground | none |
| stairs | 309 through, 6005 inside, 2871 see-through | none |
| fly | 71408 through, 44570 see-through, 17266 below ground | none |
| outside | 2647 through, 573 inside, 7674 in a tree, 6417 see-through, 8568 below ground | none |
| orbit | 1359 under ground, 312 in or under a building, 2 see-through | none |
| layers | 9644 through, 483 inside, 9504 see-through, 11411 below ground | none (recovery used 3 times) |
| reach | no valid baseline, the test walker got stuck at the start | 40 of 55 Main House rooms: **fails** |
| controls | not comparable | 106 checks, 0 failed |

Counts are steps in fault, not separate places. Falls are left out: the fall check was corrected afterwards, and the original was not run again with it.

Seed 2, stopped part way: rooms2, doors, stairs, fly, outside and orbit found no collision faults. Two things came up:
- **Open: one place where the walker gets stuck**, East Wing stair, x 13.17, y 32.39, eye height 4.85, coming from EW-L2-u05. Seen in two runs of seed 2. Cause not found.
- rooms2 lost its graphics context (out of memory) while several agents were rendering. Its result after that point is doubtful.

Two changes to the test itself: support is now looked for under the whole body, not just its centre, and falls are not counted while a layer is hidden or the slice is on.

## Rooms not reached
- 13 on L1: L1019 1020 1015 1007 1008 1009 1010 1017 1014 1011 1012 u01 1007B. This fits snags 2 and 3 in snags_interior.md: the East Wing steps are modelled as a window and the back stair runs through walls.
- L1021: no door is drawn.
- L3018: **probably the test, not the house.** A direct walk at x = 11.1 goes in and out. The gap is narrow and the test's 0.4 m steps seem to miss it.

## Speed
M4 Max, headless Chrome, lower quartile, one run each with other agents working (load about 8). Milliseconds are rough; draw calls and triangles are exact. **720p first.**

| View | 720p ms, before / after | 1080p ms, before / after | Draw calls | Triangles, M |
|---|---|---|---|---|
| South front | 6.7 / 5.8 | 5.6 / 3.5 | 771 / 318 | 1.80 / 1.46 |
| Entrance hall | 6.2 / 4.3 | 4.7 / 2.8 | 650 / 284 | 1.79 / 1.34 |
| Stair hall | 3.4 / 2.0 | 3.6 / 1.7 | 136 / 98 | 1.40 / 0.69 |
| Main room SE | 2.0 / 2.0 | 2.8 / 1.7 | 75 / 69 | 1.38 / 0.63 |
| L3 gallery | 4.0 / 1.9 | 4.3 / 1.8 | 414 / 90 | 1.67 / 0.78 |
| North portico | 4.3 / 2.3 | 4.3 / 2.9 | 439 / 193 | 1.61 / 1.08 |
| Middle Yard | 3.8 / 2.4 | 4.8 / 3.2 | 589 / 276 | 1.78 / 1.38 |
| East Wing room | 4.5 / 2.1 | 4.6 / 2.5 | 670 / 259 | 1.79 / 1.17 |
| House from the air | 5.0 / 2.7 | 6.9 / 3.3 | 780 / 323 | 1.66 / 1.34 |
| Yards from the air | 5.0 / 3.1 | 6.1 / 3.3 | 776 / 321 | 1.66 / 1.38 |

- Frames that redraw shadows, 720p: 3.7 to 8.5 ms before, 3.5 to 7.0 after. The stair hall (5.0 to 5.7) and Main room SE (3.7 to 4.7) were slower after.
- House model with four times the triangles, 720p: 2.0 to 6.1 ms before, 1.4 to 5.0 after.
- Loading is slower: 1.1 to 1.4 s, and 1.7 to 2.6 s with the heavier model.
- These figures were taken before the last collision edits.
- The viewer draws continuously while its tab is visible, even when nobody moves. Close the tab to free the graphics chip.
- KTX2 textures not done: no encoder on this machine and downloads were barred.

Railings and sash bars at 720p on a 3840 x 2160 window are complete and unbroken, but softer, with slight stepping on edges; the fanlight bars break up a little. 1080p is clearly cleaner. Pictures: img/game_resolution.jpg (720p, 1080p, Full).

## Names the model must use
- `Door...` (not `Doors`): one leaf, drawn shut, hinge on its local -X edge. `extras.swing` +1 or -1 forces the side; `extras.amb` sets its light.
- `nocollide` in the name of a node or its parent: drawn, never solid. The joinery module's `_nocollide` works, so its merge step 5 is not needed with this viewer.
- `_col`: solid, never drawn. The ornament it stands for needs `nocollide`.
- `_inside`: indoor ornament, not drawn from more than 25 m away.
- Layers `<Wing>_L1..L3`, `_Roof`, `_Portico`, and `SiteWalls`. Glass materials need "glass" in the name.
- `viewer/assets/unsure.json`: one list joining the unsure_*.json files. Floors written 2, "2" or "L2" are the same (**not yet run**); "1-2" gets its own heading. For a room to turn red, `code` must be the exact room code. A "partial" entry with a position gets a pin only. None is left in assets.

## Model faults found
- 26 door openings have solid geometry across them. Main House: L3 doors 94, 95, 91, 31 and extdoor-92; L2 doors 87 and 0. The full list with positions is in work/clip_after_seed1.txt.
- Too narrow to pass: MainHouse-L1-door-1 (0.25 m), MainHouse-L2-door-1 (0.35 m), OuterYard-L1-door-68 (0.35 m).
- Stairs that could not be walked end to end: MH-ST03 L1 to L2, EW-ST001 flights 2 and 3, EW-L1003 steps, MY-ST001 upper, MY-ST002 upper, MY-ST01, Garden steps (down), West Wing garden steps. The last few may be the test's start position.
- EW-L2-u07 has no room to stand. MiddleYard-L2-extdoor-11 opens 3.3 m up with no steps.

## Still to run, once the graphics chip is free
1. `node work/clip_test.mjs all` for seeds 1, 2 and 3 on the final build.
2. The stuck place in the East Wing stair.
3. The reach test with finer steps, for L3018.
4. The real unsure list, and the lost-graphics message.
5. The joinery and stair hall models in this viewer. The joinery notes say draw calls are 2 to 3 times higher there; merging by material will not help where every paint colour is its own material.
6. Before and after pictures: not compared again since the merging method changed.

Not tested at all: a laptop with weaker graphics, Safari, Firefox, a real touch screen, a real 4K screen.

## For the owner to decide
There is no way to fly through walls now. If an X-ray fly mode is wanted for inspecting the structure, it has to be asked for.
