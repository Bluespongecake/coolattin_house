# Stair hall: main stair, gallery, dome, L2 hall, East Wing north stair

Working copy: `/Users/maxmccormack/Library/Caches/coollattin-w-stairhall`, rebased on CORE after `check6.txt`.
167,879 triangles (budget 400,000). Whole-house GLB 20.1 MB.

## State when this was written

The last full build (14:42) went through the model check and the stair walk test. It has **not been looked at**: graphics work was stopped by the owner's order. The viewer pictures in the sheets below are from the 14:35 build, before the last fixes. Still to do, all needing the graphics chip:

1. Look at these, changed after the last pictures: floor in the L2 doorways (red board patches removed; boards put in the dining room doorway), the dark skirting on the corridor pier of the north stair, slivers of old wall behind the gallery arches, the sides of the north stair at L1.
2. Run `clip_test.mjs rooms1` (stopped part way) and `walktest.py` (last run on the build before; 49 of 54 doors passed both ways, and none of the five failures is on a hall wall).
3. Measure frame rate in the hall (never measured).

## What was built

| Part | Built | Main source |
|---|---|---|
| Main stair | 34 risers of 147 mm, 12 + 12 + 10; shaped soffits, nosings, plain bars alternating with ring panels, mahogany rail | owner's photos, `stairs_L1_L3.md`, `heights.md` |
| Gallery | guilloche edge, brackets, soffit, balustrade | owner's photos |
| 12 arches | see plan below | owner's photos, `web_int_*` |
| Ceiling | deep frieze with modillions, cove, dome inside and out, roof well raised to L3 + 5.20 m | `stair_dome.md`, owner's photos |
| L2 hall | five doorcases, N wall chimneypiece with stove, elongated hexagon paving 0.555 x 0.784 m, yellow walls. No columns: there are none | `rooms_L2.json`, `L2_hall_*` stills |
| North stair (East Wing) | 31 risers, 9 + 11 + 11, the last two flights one straight run; arcades, stone balusters, compartmented ceiling, arched windows, wall rail, moulded string | Northern Stairs photos, `stairs_L1_L3.md` 5.4, plan |

## The arches

![plan](img/detail_stairhall_arches.png)

| | Type | Hub | | Type | Hub |
|---|---|---|---|---|---|
| W1 | open doorway | ring | E1 | blind panel, fanlight | ring |
| W2 | open balcony | solid | E2 | open doorway | ring |
| W3 | open balcony | ring | E3 | blind panel, fanlight | ring |
| S1 | real door | ring | N1 | blind panel, fanlight | ring |
| S2 | blind panel, fanlight | solid | N2 | blind panel, fanlight | solid |
| S3 | open doorway | solid | N3 | open doorway | solid |

Numbered south to north on W and E, west to east on S and N.

**How each was placed.** The camera position was solved for four of the owner's photos from points whose place is known (hall corners, arch springings, balustrade corners). Median error 4.8 pixels. Positions are in the frame used before CORE update 3; heights are above L3.

| Photo | x, y | Height | Settles |
|---|---|---|---|
| Family photo 1 | 9.16, 14.54 | +1.05 | arches seen from the N side |
| Family photo 2 | 5.89, 11.93 | +1.60 | E wall and both side walls; shot from inside W2, so W2 is open |
| Gallery photo | 12.65, 14.26 | +1.35 | S wall and the S end of W |
| From below | 12.15, 13.39 | -3.35 | W wall |

W3 came from the `web_int_*` gallery pictures. When CORE moved the walls to the scan, the arch centres carried over from the photos fell within about 0.1 m of the openings on the plan. N3 is the exception: the plan opening is wider than the arch.

## Side by side

- `img/detail_stairhall_gallery.jpg`, `img/detail_stairhall_dome.jpg` (same camera as the photo; rendered before the 5.00 m level and the wall shift)
- `img/detail_stairhall_hall.jpg`, `img/detail_stairhall_northstair.jpg` (viewer, not matched cameras)

## Checks

Model check, last build against CORE:

| Check | CORE | This copy | |
|---|---|---|---|
| reversed_faces | 2 | 0 | |
| false_internal_window | 3 | 0 | |
| roof_inside_room | 1 | 0 | |
| unlit_room | 0 | **1** | MH-L1004, the space under the north stair |
| double_door_not_on_plan | 2 | **3** | L2 dining room door, a pair in Survey A |
| double_door_drawn_single | 2 | **3** | L2 N corridor door, one leaf in the stills |
| cased_opening_into_wall | 23 | 27 | the blind arches: right as built |
| coplanar_zfight | 40 | **51** | not all traced; some are mine, e.g. stair tread against its collision shape (never drawn) |

Stair walk test: no faults in 61,341 steps. The main stair is not on its list of flights that failed. `EW-ST001 flight 2 up` is on it: the walker ended at 3.50, the top, where 2.01 was expected. That is probably because flights 2 and 3 are now one straight run; not confirmed.

## Merging

1. Copy `work/detail_stairhall.py`, `work/stairhall_ew.py`, `work/hook_stairhall.py`, `tex/sh_*`.
2. Run `python3 work/hook_stairhall.py`. It patches `model.py`, `build.py`, `bake.py`, `detail_joinery.py` and `joinery_prep.py`, and can be run twice safely.
3. Run `python3 work/detail_stairhall.py`: it checks the table against `model.json`.
4. The viewer must treat names with `_col` as solid and never draw them. The game copy's viewer does; CORE's did not when last read.

`hook_stairhall.py` also changes the whole house: upright faces share one 0.8 m light grid and the bake joins corners by their normals, which removes light seams. The joinery hooks stop double linings on these arches and drop the MH-L2015 fireplace, because that hearth faces the hall.

`joinery_prep.py` writes `unsure_joinery.json` into `$SURVEY`. `rebuild.sh` points it at a private copy.

## Known gaps

Listed in `unsure_stairhall.json`, for marking in red. Not modelled: dome lantern, gallery lamps, hall wall lights. Snag 14 (West Wing roof showing in MH-L3017) belongs to the stone module and was not touched here.
