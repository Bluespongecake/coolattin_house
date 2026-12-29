# Module joinery

Clone: /Users/maxmccormack/Library/Caches/coollattin-w-joinery (rebased on the CORE files of 29 Dec 14:03).

## Built
- Windows, all wings: sashes with real panes, meeting rails, linings, soffits. Main House L2/L3: recess to the floor, apron, shutters, seats where photographed. White louvred shutters outside the two southern L2 west windows.
- Doors: leaves (six-panel, glazed, plain) on the existing nodes and hinges; frames, architraves, plinth blocks, panelled reveals, doorcases (frieze, console, plain).
- Skirtings, dado and picture rails, cornices by room, dentils, ceiling roses.
- Chimneypieces: L2 Drawing Room (2), Library, Dining, Dressing, Study; L3014, L3015, L3009, L3010, L3007. Others neutral.
- Library: bookcases, books, overmantel mirror, damask panels, wallpaper from the tour captures. Drawing Room: column screen and bracketed beam. Billiards: half-round light, low cupboard. Main Kitchen: range.
- Wall, floor and ceiling finish for each room: finishes.json. It is written by the build, so edit work/joinery_rooms.py, or add rooms_*.json, which override it field by field.

Triangles: about 155,000 (budget 500,000).

## Merge
1. Copy work/detail_joinery.py, joinery_rooms.py, joinery_prep.py, mktex_joinery.py, mktex_library.py and tex/j_*.jpg. joinery_prep.py runs from the build, with venv/bin/python.
2. build.py: hooks for detail modules (imports, skip(), door leaf(), build()). Diff against CORE.
3. model.py: the lines marked "joinery:". Openings changed are in openings_joinery.json.
4. plan.py, one line, then rerun `plan.py 2`: skewed openings are now bent with their wall. **This is a fault in CORE itself**: it shifts them, which leaves sheets of wall 5-25 mm thick across the bow windows and one Billiards Room doorway.
5. viewer/src/main.js, one condition: collision skips meshes named `_nocollide`. Without it the ornament blocks the walker.
6. TONE in detail_joinery.py lifts stated colours against the viewer's film curve. Retune it if the tone mapping changes. The stated colours in finishes.json are not lifted.

## Checks
- work/walktest.py: walks every inside door on Main House L2/L3, both ways. 52 of 55 pass. Stopped: (16.54,14.6) L3, (8.79,21.74) L3, (11.02,15.99) L2; CORE stops at the same three.
- check_model.py: no serious count above CORE's. Warnings above CORE's: skirting_across_opening 21 v 4 (counts generic boards this module does not draw), coplanar_zfight 39 v 26, glowing_door 3 v 1.
- Side by side with photographs: img/detail_joinery_*.jpg (work/vshots.py, then work/sides.py).

## Known gaps
- 81 of 103 rooms have no picture, 6 are partly seen: unsure_joinery.json (98 entries).
- Library wallpaper: parts hidden in the captures are filled with mirrored paper from the west wall.
- L2 bow window width (1.25 m) and the Kitchen range position (+/-0.5 m) are estimated.
- Dining Room north-east door: plan shows two leaves, photograph one. Built with two.
- Billiards Room north door: the lower head of the West Wing door behind shows inside the opening.
- Study fireplace: brick infill is plain tan. Books look browner than in the tour.
- Door leaves look grey in shade: the viewer gives each leaf one ambient value.
- Draw calls are 2 to 3 times CORE's, from one mesh per paint colour.
- L1009 corner hearth: not built, no picture or position.
- East Wing Main Hall: its vault is a flat ceiling.
- Not placed, room unknown: white swag chimneypiece, carved chimneypiece on teal, brown-papered basement room, servery with dumb waiter, arched blue cupboards.
