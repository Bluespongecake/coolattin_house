# Coollattin House — Audit & Fix Coverage

Updated: 2026-12-29 21:43 UTC

## Section-by-Section Status

| Section | Scope | Captured | Reviewed | Fixed | Verified | Notes |
|---|---|---|---|---|---|---|
| MH-01 | Main House Basement (15 rooms) | YES | YES | YES | YES | J1 fake doors fixed & verified |
| MH-02 | Main House Principal Floor (14 rooms) | YES | YES | YES | YES | J1, J2 (Stair Hall north double door + slots), J4 (Library hidden bookshelf door), J5 (Library fireplace clipping) fixed & verified |
| MH-03 | Main House Family Floor (24 rooms) | YES | YES | YES | YES | J1 fake doors fixed & verified across all 24 rooms |
| MH-EXT | Main House Exterior (16 views) | YES | YES | YES | YES | S1 (south west L3 lintel z-fighting), S2 (south steps plinth + basement hole) fixed & verified |
| EW-01 | East Wing Ground Floor | no | no | no | no | Next up (Section 2: Wings) |
| EW-02 | East Wing Upper Floor | no | no | no | no | Next up (Section 2: Wings) |
| WW-01 | West Wing Ground Floor | no | no | no | no | Next up (Section 2: Wings) |
| WW-02 | West Wing First Floor | no | no | no | no | Next up (Section 2: Wings) |
| WW-03 | West Wing Second Floor | no | no | no | no | Next up (Section 2: Wings) |
| WINGS-EXT | East Wing, West Wing & Inner Yard Exterior | no | no | no | no | S4 (inner court level), S5 (north forecourt bank) |
| MY-01 | Middle Yard Ground Floor | no | no | no | no | Section 3: S3, S6 |
| MY-02 | Middle Yard Upper Floor | no | no | no | no | Section 3: J6 (blocked window), S6 |
| MY-EXT | Middle Yard Exterior | no | no | no | no | Section 3: S3 (courtyard setts level) |
| OY-01 | Outer Yard & Cottage Ground Floor | no | no | no | no | Section 4: S7, S8 |
| OY-02 | Outer Yard & Cottage Upper Floor | no | no | no | no | Section 4: S7 (missing cottage corner) |
| OY-EXT | Outer Yard, Cottage & Walled Garden Exterior | no | no | no | no | Section 4: S7, S8 (roof gap/step), G1, G2 |

## Main House Fixes Committed on `grok/snag-fixes`
- **J1 (Duplicate/fake doors)**: `detail_joinery.py:reveal()` now skips doorway portal edges running perpendicular to wall-thickness normal `o`, eliminating 55+ fake panelled walls across Main House doorways (and across the whole house).
- **J2 (Fake triple-width door / Stair Hall north door)**: `detail_stairhall.py:patch_model()` widened rebuilt L2 piers (`ZM[2]=0.28`) to close the 21 cm and 11 cm dark slots beside `SH-N12.8` and `SH-S12.2`, and made `SH-N12.8` a proper double door.
- **J4 (Library hidden bookshelf door)**: `detail_joinery.py` & `build.py` moved `MainHouse-L2-cased-3` flush with the Library bookcase face, removed the white architrave on the Library side, and added matching mahogany dummy shelves + books on the Library face while keeping the Dining Room face a 6-panel white door.
- **J5 (Library fireplace clipping)**: `detail_joinery.py:library()` clamped `L["niche"]` inner bounds to `[17.52, 19.26]` clear of the marble chimneypiece flanks (`17.53..19.25`) and added solid mahogany backing behind the mirror/niche join.
- **S1 (South front L3 west end lintel clipping)**: `detail_stone.py:surrounds()` now offsets all south flank lintels (including `MainHouse-L3-dummy`) proud of the `y=-0.036` render skin.
- **S2 (South entrance floating steps & basement hole)**: `detail_stone.py:south_porch()` extended all 4 step masonry plinths down to `z=0.0` and added a solid granite apron sealing the breakfront basement gap.
