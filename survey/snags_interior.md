# Interior snags (Snagger D)

Line numbers are for `model/source/work/*.py` and `viewer/src/main.js` as they stood on 29 Dec. Coordinates are model metres (x east, y north, z up). Evidence is in `img/`. "Checker" means `check_model.py -v` lists every instance.

How it was inspected: every Main House, East Wing and West Wing room was rendered from two opposite views plus floor and ceiling. All four views were looked at for every Main House room; two for every wing room over 4 m2. 160 plan openings (every door and cased opening in and next to the Main House) were walked both ways in the real viewer, and five stairs were walked up and down. Middle and Outer Yards were not inspected.

Section D compares the model with the owner's photographs of 29 Dec, from matched viewpoints. Those photographs outrank the plans.

## A. Serious: blocks the way, or plainly the wrong thing

1. **Main House L1 is cut off from everything.** All 14 rooms are unreachable on foot. There are two causes, items 2 and 3.

2. **Steps between Main House L1 and East Wing L1 are modelled as a window.** (13.02, 22.22, z 0). The plan draws 4 risers in a 2.0 m opening. The model has a 1.25 m wall, a sash and a lintel, with the steps buried behind.
   - Image: snag_d_02_L1_cut_off_steps.jpg
   - Cause: `plan.py:89` calls any opening with 3 or more parallel lines and no door arc an `intwindow`; `model.py:131` rescues only the East Wing.
   - Fix: in `plan.py:89`, treat w > 1.5, dep > .6 and 4 or more spans as `cased`. It catches this one and (12.99, 35.9), (13.0, 26.3) on L2. Then check the flight at `model.py:88` lines up: its walker stops at (12.6, 23.4).

3. **Back stair L1 to L2 runs through walls.** MH-ST03, x 14.9 to 17.7, y 18.9 to 23. Walker stops at z 0.17 going up and at z 1.23 coming down. The lower flight passes through the solid block and the wall of store MH-L1007B, and fills the store. Headroom at the top of that flight is 1.75 m.
   - Image: snag_d_03_back_stair_L1.jpg
   - Cause: `model.py:74` copies the L3 stair box down to L1. The L1 plan shows a different start: about 7 treads rising EAST from (14.3, 17.9) to (16.3, 17.9), 1.2 m wide, into the solid block at x 16.3 to 18.0, y 17 to 19.4.
   - Fix: replace the L1 `ustair` with the plan's first flight plus a turn inside the block; remove the block from `WALL[1]`; carry the store's walls only up to the stair soffit. The hidden part of the route is not drawn (see unsure_D.json).

4. **The same stair is the wrong shape from L2 to L3, and pokes into the Dressing Room.** Treads show on the west wall of MH-L2007 at (17.7, 19 to 21.5, z 3.7 to 5.9). It can be walked, but the scan plan shows flights round an open rectangular well, with short treads at the north end.
   - Images: snag_d_03 (right), L2_plan_Q4_corridor_stair2_dressing.jpg
   - Cause: `ustair` (`model.py:52-61`) makes a plain dog-leg; the stair box is 1 to 14 cm wider than the L2 stairwell.
   - Fix: clip the box to the L2 room MH-L2-u06, and build west flight, north flight and east flight round the well (about 15.5 to 16.35, 18.5 to 21.4).

5. **All Main House L1 windows are walled up from outside.** 9 of the 10 are fully covered; every one looks at the back of render.
   - Image: snag_d_01_L1_windows_walled_up.jpg
   - Cause: `model.py:197` wraps the plinth band round the house from z -0.4 to 4.02 with no openings. The windows run z 1.25 to 2.35.
   - Fix: subtract the L1 window rectangles from the band, i.e. split it at 1.25 and 2.35 and cut the quads (grown by the plinth depth) from the middle strip. Ground outside is at 1.12 on the west, so sills are only 13 cm above grass: check heights with the exterior survey.

6. **Main House L1 has no light at all.** Floor light is exactly 0 in all 14 rooms, so the viewer shows flat grey with no shadows. Item 5 is one cause. The other: `bake.py:9-11` leaves the terrain in the bake, and the terrain passes through these rooms at z 1.0. The viewer hides it with the footprint mask, the bake does not.
   - Fix: in `bake.py`, delete terrain faces inside the footprint (or lower them below z -1) before baking. Do it together with item 5.

7. **Stair gallery: four blind arches are wrong.** East wall (13.70, 9.50) and (13.87, 14.27), south wall (9.96, 8.31): the model has full sash windows. North wall above the stair (9.94, 15.28): the model has a bare recess.
   - The photographs show all four as blind doorways: glazed half-round fanlight with 3 bars and a half-round hub, flush wall-yellow panel below, fluted pilasters, moulded archivolt, panelled reveals.
   - Images: snag_d_04_gallery_false_windows.jpg, snag_d_21_match_gallery.jpg; compare `images/Interiors/family_levle.jpeg` and `family level.jpeg`.
   - Cause: `plan.py:89` and `model.py:132-143` for the three windows; the recess is plan kind `cased` with a wall behind it.
   - Fix: give the gallery its own arch type in the `gal` test at `model.py:147`. No sash.

8. **Two arches on the west wall open straight on to the stairwell.** (5.99, 11.86) and (5.99, 14.39). The walker falls 1.7 to 2.4 m on to the stair.
   - The photographs settle (5.99, 11.86): it is an internal balcony. The opening goes down to L3 floor level, with an iron balustrade and mahogany rail across it, fanlight above, fluted pilasters on plinths, and scrolled brackets below the floor line. You look through the room behind to its west window.
   - (5.99, 14.39) has the same pilaster, archivolt and bracket. Its filling is hidden behind the stair in every photograph.
   - Images: snag_d_05_gallery_west_arches_open.jpg, snag_d_21_match_gallery.jpg; compare `images/Interiors/family_level_stairwell_detail.jpeg` and `Stairwell.jpeg`.
   - Cause: plan kind `cased` becomes an open hole at `model.py:145-152`.
   - Fix: keep the sill at floor level and add the balustrade, fanlight and brackets. Use the same for 14.39, marked unsure.

9. **Full-height slots where doors should be.** No lintel, frame or door, and a 16 to 24 cm skirting board lies across the threshold.
   - Library to Dining Room: x 15.05 to 16.01, y 7.3 to 8.5, L2. The scan plan confirms the doorway.
   - Gallery to the south lobby: x 11.94 to 13.22, y 7.5 to 8.6, L3. The photo shows a wide arched doorway with fanlight and deep panelled linings.
   - Two more in the East Wing stair arcade at (13.0, 29.5) and (13.0, 32.8), L2.
   - Image: snag_d_06_full_height_slots.jpg
   - Cause: `plan.py:91-92` throws the opening away because the wall is thicker than 1.15 m (or 0.95 m), after the wall has been left open.
   - Fix: raise the limit to 1.35 m when a room lies on both sides. Add these openings to `dq` (`model.py:307`) so the skirting is cut.

10. **Rooms lost or carved up by the same rejected openings.** `plan.py:76` seals rooms with every candidate opening, including those rejected at lines 91-93.
    - Missing altogether: MH-L1016, MH-L1018, the small WC at (10.8, 19.1) on L2, and most of MH-L3001B. MH-L1019 is cut diagonally with 2.4 m of skirting across open floor. The East Wing room labelled MH-L1004 and the L2 rooms MH-L2006 and EW-ST001 carry no code.
    - Fix: decide rejections first, then seal with accepted openings only.

11. **Invented doors.** None of these is on the plan:

    | Where | Model | Plan |
    |---|---|---|
    | (10.04, 17.73) L3 | 3.19 m double door across MH-L3018 | one 0.86 m door at (11.02, 17.54) |
    | (9.00, 7.14) and (6.83, 7.14) L3 | 2.0 m double doors both sides of bathroom MH-L3013 | solid walls |
    | (16.64, 14.60) L3 | 1.43 m double door, bath to L3001B | solid partition |
    | (17.16, 19.34) L3 | "external" door from a WC, dropping into the back stair | WC cubicle, no such door |
    | (11.01, 15.69) L2 | door into solid wall | cupboard back |
    | (13.03, 17.11) L2 | 2.3 m double door across the corridor | nothing |

    - Image: snag_d_07_bogus_doors_L3.jpg
    - Cause: the second pass in `plan.py:62-74` joins facing walls across a whole small room whenever a door arc crosses it; `dedupe` (`model.py:169-182`) then keeps the WIDEST candidate and drops the true door.
    - Fix: reject an opening wider than 1.6 m unless it has two arcs; make `dedupe` prefer the candidate whose width matches the arc radius.

12. **Wrong door widths and leaves.** 15 double doors have only one swing on the plan, and 10 plan double doors are single leaves (checker).
    - The gallery to corridor door at (12.88, 14.90) is 1.39 m double; the plan has one leaf.
    - The hall to corridor door at (13.03, 15.69) is 2.27 m wide and square. The scan shows a narrow door under a plain white half-round tympanum.
    - Library to Drawing Room (13.25, 4.13) and Dining to Dressing Room (21.92, 14.87) should be double.
    - Cause: `dbl=wdt>1.35` at `model.py:152`. Fix: use the arc count from the plan.
    - Note: two arcs can also mean one door on each face of a thick wall, e.g. (2.01, 22.79) and (7.64, 16.28). Check each against the plan.

13. **Missing stairs.**
    - MH-ST004: on the L2 plan at x 5.2 to 7.3, y 23.9 to 24.7, on the L3 plan at x 3.7 to 4.6, and clear in the scan. It is the only way to West Wing L3, so 12 room polygons there cannot be reached. The door at (4.66, 24.31, z 7.3) opens on to a lead slab and a 3.8 m drop.
    - A stair drawn on the L1 plan at x 8.2 to 10.0, y 24.5 to 25.4 in the East Wing hall.
    - Images: snag_d_13_ww_L3_drop.jpg, L2_plan_Q2_billiards_wc.jpg
    - Cause: neither was entered in the stair list (`model.py:63-90`). `plan.py:88` also took the L3 treads for an external door.
    - Fix: add both flights and floor holes; delete `WestWing-L3-extdoor-33`.

14. **East Wing main stair is blocked.** Walker stops at z 0.59 going up and at 2.05 coming down. All 27 sampled points of flight 2 are inside L1 walls and headroom is 0.40 m. Tops of L1 walls show as grey stone inside the well.
    - Image: snag_d_11_ew_stair.jpg
    - Cause: the little rooms under the stair (EW-L1005, MH-L1004) have walls to full height z 3.2; `model.py:78-86` never trims them.
    - Fix: cut L1 walls to the flight's underside inside the stair footprint and give those rooms a sloping soffit. 11 arcade openings on L2 also face the well with no balustrade.

15. **WC cubicle turned into a window.** (9.19, 21.17, L2): a 1.09 m deep block with a sash fills the west cubicle of MH-L2016. A lintel 2.39 m long also crosses the wash-basin alcove at (11.12, 21.18).
    - Cause: `plan.py:89`. Fix: reject `intwindow` where dep > 0.9.

## B. Clearly wrong to the eye

16. **Main stair and stair hall do not match the scan.** The stair itself walks correctly from the front door to the gallery.
    - Rails run on both sides of each flight, including against the wall. The scan shows the open side only.
    - No rail on either landing, and the flights' rails do not join each other or the gallery rail.
    - Plain square bars; should alternate with panels of stacked rings, with a mahogany rail and scrolled newel.
    - Hall floor is timber boards; should be hexagonal stone flags.
    - Blocky step undersides; should be moulded nosings and scrolled soffits.
    - Gallery underside should have beams and panels.
    - Images: snag_d_09_stair_hall_rails_floor.jpg against L2_hall_S_drawing_door_flight1.jpg, L2_hall_NW_doors_under_stair.jpg and L2_hall_soffit_gallery_opening_from_below.jpg
    - Cause: `build.py:153` (`(1,-1) if 'ST02'`), `build.py:157` (empty section), `build.py:303`, and the `fl=` floor choice in the element loop of `build.py`.

17. **Doors glow white in nearly every room.** 58 leaves are more than four times brighter than the rooms they join. On L1 doors are 0.17 to 0.26 in rooms at 0.
    - Image: snag_d_15_white_doors.jpg
    - Cause: `bake.py:40` averages all nearby joinery, including undersides at floor level. Those look down through the bottomless slab at white sky: L1 undersides average 0.85, sides 0.0. One flat value per leaf is then multiplied up by the exposure in `main.js:177`.
    - Fix: average only faces with |normal z| < 0.1, or bake the leaves shut. Also give L1 slabs an underside.

18. **Fireplaces are bare holes.** 16 in all, 11 in the Main House, with no chimneypiece, hearth or grate. Three on L2 are worse, cut as 2.55 m high empty doorways: Drawing Room (3.19, 7.49) and (9.89, 7.49), round study (1.45, 8.08). Those in L3010, L3014, L3018 and the corner one in L1009 are missing.
    - Image: snag_d_08_fireplaces.jpg
    - Cause: `plan.py:33` counts only hatch lines under 0.6 m and `plan.py:87` needs 4. The Drawing Room pair score 3, the study 0.
    - Fix: count hatch lines up to 1.2 m, lower the limit to 3, and add chimneypieces from the survey.

19. **Arches are cut in 14 steps like a saw blade**, and the space above gallery doors is an open hole with no fanlight. A flat square architrave crosses the arch.
    - Image: snag_d_10_arches_stepped.jpg
    - Cause: `slices` at `model.py:92-97`; `build.py:286-289` draws square architraves for all doors; only `fan` doors get glass.
    - Fix: build the arch as one curved face with 32 segments, and add fanlight, archivolt and pilasters (item 31).

20. **Dimension arrowheads built as little full-height pilasters.** 76 rooms, 42 of them in the Main House. Each is about 0.1 m wide and 0.05 m proud, usually mid-wall, and makes a lump in the cornice and skirting.
    - Image: snag_d_18_nibs.jpg
    - Cause: `extract.py:29-35` treats every filled shape as wall. The triangles touch the wall, so the size filter at `plan.py:10` misses them.
    - Fix: in `extract.py`, drop filled triangles smaller than about 0.02 m2 before the union. This one line cleans most rooms.

21. **Corridor MH-L2 (x 11.9 to 14.1, y 15.7 to 26) is chopped into three** by lintels at (13.0, 17.78) and (13.0, 20.60). The scan shows one long hall with shallow nibs.
    - Image: snag_d_16_corridor_lintels.jpg
    - Cause: nib pairs read as `cased` openings. Fix: delete those two openings and the bogus door in item 11.

22. **West Wing roof comes through the wall of bedroom MH-L3017.** A black strip about 5 m long at (1.2 to 6, 22.7, z 10.8).
    - Image: snag_d_14_roof_in_L3017.jpg
    - Cause: `model.py:233` starts the roof at the wing's south edge less a 0.32 m overhang, which is inside the Main House wall.
    - Fix: no overhang on the south side; clip the roof at the Main House outer face.

23. **West Wing WW-L1027 and WW-L1028 have no ceiling.** You see black lead and a strip of daylight round the edge (17.7 and 27.9 m2).
    - Image: snag_d_12_ww_no_ceiling.jpg
    - Cause: `model.py:157-161` gives single-storey parts a lead slab shrunk by 0.25 m and no ceiling. Fix: add a `CeilingSlab` for that area.

24. **A 0.7 m high ledge of Main House floor sticks into three East Wing L1 rooms** (EW-L1003, EW-L1006, EW-L1-u03) at y 23.1 to 23.64, with skirting hanging off it.
    - Image: snag_d_19_ew_slab_step.jpg
    - Cause: the wing boundary is a straight line at y 23.64 (`model.py:20`), north of the real wall. Fix: subtract East Wing L1 rooms from the Main House L1 slab.

25. **Drawing Room beam has a dead black underside.** (6.3, 1 to 7.3, z 7.66).
    - Image: snag_d_17_beam_black.jpg
    - Cause: one face whose four corners are buried in the cornice, so baked light is 0. `bld` at `build.py:122` does not subdivide `Joinery`. Fix: add `Joinery` to that list, or stop the beam at the cornice.

## C. Minor

26. **More unlit or dark rooms.** 9 Main House rooms on L2 and L3 have no usable baked light: L2013, L2014, L2015, L2-u03, u05, u06, u07 and L3001B, plus L3003 nearly so. The lobbies and WCs are windowless with doors baked shut. The back stair u06 has a north window on L3 that should light it. Fix: raise `uFloor`, or bake with internal doors open.
27. **Dome ceiling shows a ring of dark spikes** where long thin triangles meet the opening (9.9, 11.9, z 12.1); snag_d_20_dome_ceiling.jpg. It goes away when the flat ceiling is replaced by the cove in item 32.

28. **Door leaves that open into a wall:** 12, mostly the invented doors above. The two at (4.88, 8.51) L3 are real.
29. **WC cubicle doors on L2 are 0.53 m wide** and the walker is 0.60 m, so neither cubicle can be entered. Fix: use 0.62 m or reduce the walker's 0.3 m radius (`main.js:132` onward).
30. **Coplanar faces of different materials:** 34 pairs. The largest are ceiling slab edges drawn twice (`build.py:143`) and window sills flush with walls. No flicker was seen in the stills. Fix: drop the second `b.prism` side faces.

30b. **Dark stone under every door head and lintel.** The underside of the wall over each opening is painted with outside material (cement in the Main House, ashlar in the wings), so it reads as a dark slab. Seen in snag_d_16, snag_d_23 and most rooms.
    - Cause: `cap` at `build.py`, in the element loop, is passed as the bottom face of every `Walls` prism. Fix: use plaster for the bottom face when the opening is internal.

## D. Against the owner's photographs of 29 Dec

Heights marked "est." come from solving the camera of `family_levle.jpeg` against plan positions, with L3 floor held at 8.4. Fit error is 26 px in a 4032 px image, so treat them as good to about 0.15 m, and 0.3 m for the dome.

### Stair hall and gallery (`family_levle.jpeg`, `family level.jpeg`, `Stairwell.jpeg`, `dining_room_entrance_detail.jpeg`)

31. **Gallery openings have no architecture.** Real: every arch has fluted pilasters with leaf-and-scroll capitals, plinth blocks, dentilled transom, two-ring moulded archivolt and fanlight. Model: bare holes.
    - Est. heights above L3 floor: transom top 2.2 m, outer crown of arch 3.0 m.
    - Doors are 6-panel, painted off-white, and set in deep panelled reveals. The model shows blank slabs.
    - The opening at the west end of the south gallery (5.98, 9.39) has a fanlight, transom and pilasters like the rest. The model has a bare stepped arch.

32. **Dome and ceiling are the wrong form.** Images: snag_d_21, snag_d_22.
    - Real: a deep plain plaster cove rises from the cornice on all four sides to a round opening. Model: flat ceiling at z 12.1 with a white drum.
    - Est.: underside of frieze z 12.1, top of cornice z 12.5, bottom rim of the opening z 13.3, glass edge z 13.8. The model needs about 1.2 m more height at the opening.
    - Est. radius: 1.8 m at the bottom rim and 1.6 m at the glass. Model 2.3 m.
    - Real rooflight: 20 straight radiating bars (counted), a band of interlaced rings near the edge, a small spiked hub, and an iron lantern hanging from it. Model: 16 curved ribs on a tall dome, no band, no hub detail.
    - Rim: two enriched bands, leaf below and flutes above. Model: plain white.
    - Cause: `build.py` dome block (n=32 with ribs on every second one, DR 2.3) and the L3 `CeilingSlab` in `model.py`. Check the new height against the roof outside.

33. **L3 cornice is wrong.** Real: decorated frieze, small modillion blocks and dentils, all white. Model: a plain stepped moulding.

34. **Balustrade.** Real: one plain bar, then one panel of about ten stacked rings, repeated along the stair and gallery. A mahogany rail runs unbroken, curving up at each turn and ending in a scroll at the foot. Model: plain bars and black rail, broken at every turn, plus a second rail on the wall side.

35. **Gallery edge.** Real: white fascia with a band of interlaced circles, on brackets, with cross beams on the soffit. Model: plain slab edge. The photograph also puts the south edge of the opening nearer y 10.7 than the model's 10.29 (est., one point only).

36. **Stair.** Real: pale stone treads with a rounded nosing, each cantilevered with a shaped underside. A white skirting follows the stair up the wall. Model: square blocks with a saw-tooth underside and no wall skirting.

37. **Colours and floors.** Real: L2 and L3 walls are yellow, joinery off-white, L2 floor large pale hexagonal stone, L3 floor wide worn grey-brown boards. Model: cream walls and orange-red boards on both floors.

38. **Dining Room door (14.37, 11.56).** Real: a wide architrave, a frieze of rosettes and fret blocks, and a projecting cornice that breaks forward at the ends. The door stands in panelled linings with a panelled soffit. Model: a plain recess with the leaf at the far side. The same doorcase shows on the door from the hall seen in `Northern Stairs.jpeg`.

### East Wing north stair (`Northern Stairs.jpeg`, `northern_stairs.jpeg`; image snag_d_23)

The view matches flight 1 looking west and flight 3 looking south, so the plan layout is right.

39. **Arcade is square instead of arched.** Real: round arches with keystones on paired pilasters, moulded capitals and tall plinths, at the head of the stair and along both sides. Model: square openings with dark stone lintels. Cause: `intwindow` turned into `cased` at `model.py:131`. Fix: use an arched type.
40. **Ceiling.** Real: one high ceiling runs the length of the stair in large sunk panels, with a dentilled cornice and a frieze of triglyphs. Model: each bay is boxed in by a wall dropping to the lintel.
41. **Windows.** Real: arched sashes with a rounded head and margin panes, each inside a larger blind arch, standing on a string course at L2 level. Model: nearly square heads and no surround.
42. **Stair walls and rail.** Real: solid plastered walls both sides, a sloping white moulding along the top of the inner wall, a moulded skirting, and a timber handrail on brackets. Model: a balustrade of iron bars on one side. Cause: the balustrade rule at `build.py:153`.
43. **Finish.** Real: grey stone steps with moulded nosings, pale ochre walls, weathered off-white trim. Model: cream throughout.
44. **View through.** From the stair the photograph looks straight through the L2 corridor and hall to daylight on the south lawn. The model has two false lintels and an invented double door in the way (items 11 and 21).

### Library (`Library_night.jpeg`; image snag_d_24)

The photograph looks north at the fireplace (18.46, 7.49), with the Dining Room doorway at far left. The model has both in the right places.

45. **Chimneypiece missing.** Real: carved veined marble in brownish yellow, with scrolled brackets, a shaped opening and a central shell; iron and brick grate; brass fender. Model: a bare hole.
46. **Overmantel missing.** Real: tall mirror in a dark mahogany frame with a broken pediment.
47. **Bookcases missing.** Real: built-in mahogany bookcases fill the wall both sides of the fireplace, with cupboards below. They pass over the Dining Room doorway. Between them and the mirror are panels of gold damask.
48. **Wall finish.** Real: hand-painted style paper with birds and blossom above the bookcases, seen on the opposite wall too in the mirror. Model: plain cream.
49. **Ceiling.** The mirror shows a patterned ceiling, a round central rose and a decorated cornice and frieze. Model: plain.
50. **Dining Room doorway.** Real: a finished doorway with a head, under the bookcase. Model: a slot to the ceiling (item 9).

## Clean results
No reversed wall faces, no stretched textures, no overlapping openings, no missing floors in the Main House. The main stair can be walked both ways, and front door to stair hall to gallery to L3 works.

## Not checked
Holes to the sky were looked for by eye and by floor and ceiling coverage, not by ray casting. Heights were not judged: they are all provisional.
