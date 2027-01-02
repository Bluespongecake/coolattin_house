# Floor-to-Floor Vertical Alignment Diagnosis (Before Fix)

## Root Cause
1. **Separate per-floor plan registration (`geom.py` / `plan{1,2,3}.json`)**:
   - `geom.py` registers Floor 1, Floor 2, and Floor 3 with global per-sheet affine constants (`S1=8.965`, `R2=0.9733`, `R3=1.0262`, `N3`) fitted primarily to the Main House rectangle (`[0, 23.82] x [0, 23.62]`), plus piecewise 1D warps (`XZ`, `YZ`) that only act inside the Main House box.
   - Outside the Main House rectangle (East Wing, West Wing, Middle Yard, Outer Yard, and the Main House E/W semicircular bows), each floor sheet retains residual translation, rotation, and scale drift:
     - **Outer Yard L2**: `+1.82%` scale error and `-20.7 cm` Y-shift relative to L1 (median wall offset `17.2 cm`; similarity fit drops it to `0.3 cm`).
     - **Middle Yard L2**: `dy = -23.4 cm`, `dx = -5.1 cm`, `rot = -0.134°` relative to L1 (median wall offset `6.7 cm`, p90 `29.3 cm`).
     - **East Wing L2**: `dy = -9.8 cm`, `s = 0.9942`, plus local wall-face spread (L2 east wall `+7 cm` east, west inner-court wall `+15 cm` west, octagonal bay NE face `+19 cm` outward vs L1; median `7.1 cm`, p90 `18.7 cm`).
     - **West Wing L2 & L3**: shifted relative to L1 (notably the east inner-court wall at `x=3.98` on L2/L3 vs `x=4.10` on L1 — a `12.1 cm` plumb step; median `10.4 cm` L2->L1, `11.3 cm` L3->L1).
     - **Main House E/W semicircular bows**: outside the `[0, 23.82]` warp table, L3 bows sit `14–24 cm` inward from L2 and L1 bows differ by up to `28 cm`, even though the main rectangular block is within `0.1–1.4 cm`.
2. **Independent per-floor opening extraction**:
   - Each floor's windows and exterior doors are traced independently from its own plan sheet, producing `6–19 cm` median (up to `39.9 cm` max) horizontal along-wall drift between openings that stack vertically in the real building, plus inconsistent widths between matching window types.

## Baseline Exterior Wall-Line Offsets (True Exterior Perimeter)
| Wing | Floor Pair | Raw Median | Raw Mean | Raw P90 | Raw Max | Best-Fit Similarity (dx, dy, rot, scale) | Post-Sim Median |
|---|---|---:|---:|---:|---:|---|---:|
| MainHouse | L2 -> L1 | 0.7 cm | 4.4 cm | 10.5 cm | 74.9 cm | dx=-1.2cm, dy=-0.6cm, rot=-0.027°, s=0.99914 | 0.8 cm |
| MainHouse | L3 -> L2 | 1.1 cm | 4.7 cm | 14.5 cm | 72.2 cm | dx=+0.0cm, dy=+2.2cm, rot=-0.029°, s=1.00219 | 1.7 cm |
| EastWing | L2 -> L1 | 7.1 cm | 9.0 cm | 18.7 cm | 44.2 cm | dx=-0.6cm, dy=-9.8cm, rot=-0.060°, s=0.99422 | 5.0 cm |
| WestWing | L2 -> L1 | 10.4 cm | 9.6 cm | 12.9 cm | 62.1 cm | dx=+3.8cm, dy=+7.4cm, rot=+0.058°, s=1.00232 | 7.3 cm |
| WestWing | L3 -> L1 | 11.3 cm | 11.9 cm | 14.6 cm | 76.4 cm | dx=+9.7cm, dy=+5.0cm, rot=-0.202°, s=0.99677 | 4.8 cm |
| WestWing | L3 -> L2 | 0.8 cm | 3.6 cm | 9.3 cm | 77.4 cm | dx=+3.2cm, dy=+0.3cm, rot=+0.139°, s=0.99767 | 1.7 cm |
| MiddleYard | L2 -> L1 | 6.7 cm | 11.4 cm | 29.3 cm | 57.0 cm | dx=-4.8cm, dy=-21.8cm, rot=-0.108°, s=1.00026 | 3.2 cm |
| OuterYard | L2 -> L1 | 17.2 cm | 20.0 cm | 25.1 cm | 25.4 cm | dx=+1.6cm, dy=-20.7cm, rot=-0.026°, s=1.01820 | 0.3 cm |

## Baseline Exterior Opening Stacking Offsets (within 0.6 m along-wall, 0.8 m across-wall, normal dot > 0.9)
| Wing | Floor Pair | Matched | Along-Wall Median | Along-Wall Mean | Along-Wall P90 | Along-Wall Max | Plumb Median | Plumb Max | Width Diff Median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MainHouse | L2 vs L1 | 12/17 | 7.1 cm | 9.1 cm | 18.6 cm | 25.4 cm | 3.3 cm | 21.3 cm | 7.6 cm |
| MainHouse | L3 vs L2 | 17/20 | 13.1 cm | 13.2 cm | 25.0 cm | 37.7 cm | 3.6 cm | 25.2 cm | 12.0 cm |
| EastWing | L2 vs L1 | 13/17 | 6.4 cm | 10.2 cm | 17.7 cm | 35.2 cm | 3.4 cm | 20.8 cm | 15.2 cm |
| WestWing | L2 vs L1 | 7/12 | 8.8 cm | 10.8 cm | 18.8 cm | 28.7 cm | 12.1 cm | 12.6 cm | 20.3 cm |
| WestWing | L3 vs L1 | 6/13 | 13.9 cm | 14.6 cm | 26.1 cm | 28.2 cm | 12.1 cm | 12.7 cm | 9.7 cm |
| WestWing | L3 vs L2 | 10/13 | 18.6 cm | 18.8 cm | 33.1 cm | 36.3 cm | 0.7 cm | 18.1 cm | 22.3 cm |
| MiddleYard | L2 vs L1 | 20/31 | 13.9 cm | 14.3 cm | 24.9 cm | 39.9 cm | 6.3 cm | 21.0 cm | 24.6 cm |
| OuterYard | L2 vs L1 | 6/7 | 12.4 cm | 15.9 cm | 26.3 cm | 28.0 cm | 18.0 cm | 19.6 cm | 36.6 cm |

### Notable Worst Offenders
- **East Wing octagonal bay**: L2 centre window `EastWing-L2-window-32` is `12.1 cm` off-axis from the L1 glazed French doors (`EastWing-L1-extdoor-25`) and `66.8 cm` narrower (`1.10 m` vs `1.77 m`, though in the photo the L2 window matches the L1 door width closely); L2 narrow window `window-9` is `16.6 cm` off from L1 `window-0`; L2 inner-court `window-16` is `35.2 cm` off from L1 `window-35`; bay NE canted wall projects `+19 cm` past L1.
- **Main House**: `L3-window-45` (east flank) is `37.7 cm` off from `L2-window-57`; `L3-window-33` (west flank) is `23.8 cm` off from `L2-window-54`; `L3-window-28` (south front) is `17.2 cm` off from `L2-window-51`; bow windows on L3 are `20–27 cm` off-axis and `21–25 cm` out of plumb vs L2.
- **West Wing**: entire east inner-court wall steps `12.1 cm` inward above L1; L3 openings drift up to `36.3 cm` from L2.
- **Middle Yard**: `L2-window-74` is `39.9 cm` off from `L1-window-37` (and `11.2 cm` out of plumb).
- **Outer Yard**: `L2-window-2` is `28.0 cm` off-axis and `19.5 cm` out of plumb from `L1-window-38`.
