# Exterior stonework and roofs (module `stone`)  STATUS: built; final bake and last look NOT done (graphics stop, 29 Dec 14:42)

Clone: /Users/maxmccormack/Library/Caches/coollattin-w-stone. Based on CORE as of 14:34 (model with the new back stairs).

## Not yet verified
1. Two late edits have never been baked or looked at, and the checker has not run on them:
   - West Wing top garden windows now use the inner outline (they sat proud on small boxes). Built, not seen.
   - Bake floor for buried corners uses the 75th percentile, not the median (`lift` in detail_stone.py). Cures a black strip right of the north door. Cause confirmed from the exported file (58 % of those faces are buried); cure not run.

2. Roofs were checked in aerial overlays and Blender, but the close viewer shots of the roofs did not finish.
3. The side-by-sides detail_stone_*.jpg predate the last fixes (14:27 to 14:30).
4. Collision shapes (STONE_COL=1) build without error; never tried in a viewer.
5. No frame-rate measurement of this module.
To finish: `work/all.sh` (build, bake, pack, compress, viewer, checker), then `node work/shot.mjs` (set to 1280x720).

## Built
Main House: cornice and modillions, pediment with arms, strings, sill courses, plinth, lintels, south porch and steps, bows, roofs, six stacks, downpipes.
East Wing: cornice, blocking, canted bays, arched windows, two stair-hall lower windows, blank plaque, roofs, three stacks, north portico with doorcase, overlight and balusters.
West Wing: cornice, strings, louvred shutters, garden door and steps, barred north windows, box with flat roof, roofs with hidden valley, four stacks.
North court: curved screen wall and gateway, court wall and door, lean-to. Middle Yard: all elevations, cart bays with the fourth bay, blind panels, oculi, roofs, rooflights, stacks, north wall, piers, gates, setts. Terrace walls.
Dome: left alone, kerb opening c=(9.923,11.903) r=2.3.
Triangles: 122,417 of 400,000. Textures: 12 sets (tex/st_*, 36 files, 18 MB) from the owner's photographs and stills; no people, vehicles or belongings.

## Checker against CORE (last full run, before late edit 1)
No serious count above CORE except skirting_across_opening 24 against 23. Better: internal_window 9/11, cased_opening_into_wall 22/23, dark_room 8/10. MH-L3017 clear. The one roof_inside_room left is the dome.

## Merge
Files: work/detail_stone.py, work/patch_stone.py, work/mktex_stone.py, work/stain_ext.npz, tex/st_*. Run patch_stone.py on fresh core scripts: every rule must match once or it stops.
It changes build.py (7 rules), bake.py (2), model.py (25) and, please note, two JOINERY files: detail_joinery.py (4) and joinery_prep.py (1).
Joinery and core faults found, all fixed by the patch:
- a lining sheet covered the front door and fanlight from outside;
- a 3 mm wall crack let room WW-L3-u01 leak out and paint the north wall;
- 73 outside faces were repainted as room walls;
- joinery's own sills and lintels doubled the stone ones;
- a 14 cm strip of West Wing garden front and its corner window were given to the Main House.
Openings: Main House L2 and L3 windows are left to joinery, except the L3 corner window moved to the West Wing. The front door height (3.55 to 3.27) is mine.
WW-L1028 is an open court, not a room. joinery_prep writes into SURVEY: set SURVEY to a copy when testing.
Collision: STONE_COL=1 adds SiteWalls_L1_Stone_col (boxes, ramps). The viewer must hide it, collide with it, and stop colliding with the *_Portico objects.

## Heights and scale
heights_ext.json. Levels that disagree: East Wing L1 about -.95 (model -.70); West Wing L1 probably about -1 at the north end (model 0); Middle Yard L1 -1.10 (patch applies it). Main House L3 8.5 agrees.
Pediment apex: I read 15.41 to 15.50, Survey C 15.26; built at 15.28. Cornice bed: I read 12.43, built at C's 12.36.
South front: my estimate 24.2 +-0.3 m, but weak, because my cameras take their scale from the plan. The scan gives 24.1 +-0.15, C 24.4, model 23.82. East-west is about 1.5 % small, north-south under 1 %. Nothing rescaled.
Dome reads c about (10.1 to 10.25, 11.7 to 11.9), r 2.05 to 2.1 in my cameras, against 2.3 in the model: for the stair hall.

## Terrain errors seen (not mine)
Ground too high at the north portico and against the East Wing north wall (a bank stands at the stair-hall window); too high to the east (East Field camera is under it); lawn too high at the West Wing garden door, hiding its steps; north court should be about -1.8; yard setts -1.1; yard garden lawn 1.6.

## Nobody could see
unsure_stone.json, 13 entries. Also: Main House L1 west windows have white bars in the 4K still; not modelled (joinery).
Tall chimney on the yard's south range: in the 2021 pictures, gone in the newer photograph, left out.
