# Handoff for Claude — Coollattin House Model Audit (29 Dec 2026, 23:05 UTC)

## PR status on GitHub (Bluespongecake/coolattin_house), as of 29 Dec ~23:00 Europe/Dublin

Base everything on `main`. The PRs are stacked, so merge them in this order:

1. **PR #1, `grok/snag-fixes`: MERGED** into main (merge commit `481c894`). Main House J1 (fake panelled door portals; this is a general fix for all wings), J2, J4 (first version), J5, S1, S2 (first version).
2. **PR #2, `grok/mh-followups`: MERGED** (merge commit `c00897a`): owner corrections. J4 is the library jib door, rebuilt as a full-width flush bookcase leaf hinged on the east jamb that swings into the library through the viewer's door system. S2 grades the south driveway flush to the wall with a slim 0.52 m granite apron, because the owner confirmed there is no sunken area.
3. **PR #3, `grok/east-wing-fixes`** (open, https://github.com/Bluespongecake/coolattin_house/pull/3): EW-1/S5 (north forecourt flat at -1.72, bank removed from the screen wall), EW-2 (east flank slope unburies the octagonal bay double door), EW-3 (two blocked vestibule doors removed; the owner may say they are real).
4. **PR #4, `grok/west-wing-fixes`** (open, stacked on #3, https://github.com/Bluespongecake/coolattin_house/pull/4): WW-1/S4 (WW north courtyard flat at -1.72), WW-2 (L3 duplicate window over door-16), WW-3 (four blocked windows removed).

The box-local branches with these names were rebased before the PRs were opened. Treat GitHub as the source of truth.
Before/after images are on Grok's box at `/workspace/coolattin_audit/pr_main_house/`, `pr_east_wing/` and `pr_west_wing/`.

Owner rulings this session: the south front driveway is flush to the wall, with a slight paved apron and no lightwell. The library jib door must be flush with the bookcases. The noisy book textures are only a software-render artefact, so ignore them.

## Next Up (Not Yet Patched — Diagnostics Ready)

4. **Middle Yard Ranges (Section 3)** — diagnostics already run in `/workspace/coolattin_audit/diag_my_exact.py`, `check_all_win_slivers.py`, `check_w99.py`:
   - **S3**: Middle Yard L1/L2 room levels (`L1 z0=-1.1..3.0`, `L2 z0=3.3..5.8`) vs courtyard ground level.
   - **S6 (Missing floors/ceilings)**: L2 `FloorSlab` missing in `MY-ST03`, `MY-L2-u02`, `MY-L2-u04`, `MY-L2-u07`; L1 ceilings uncovered in `MY-L1003`, `MY-L1002`, `MY-L1-u01`, `MY-ST002`, `MY-ST001`.
   - **J6 (Blocked windows & doors)**:
     - `MiddleYard-L1-intwindow-39` (`-9.84, 43.49`) blocked by `0.15 m` wall.
     - `MiddleYard-L2-window-37` (`-11.28, 30.74`) blocked by `0.47 m` wall.
     - `MiddleYard-L2-window-99` inside `MY-L2029` blocked by `0.043 m` wall sliver.
     - `MiddleYard-L2-window-97` & `98` (`y=64.16`) have no nearby room.
     - 6 blocked doors (`door-57` L1; `door-85..88`, `door-2` L2).

5. **Outer Yard & Cottage (Section 4)** — not yet captured/fixed:
   - Outer Yard roof height step/gap and 5 L2 windows with no nearby room (`OuterYard-L2-window-0, 1, 2, 5, 6`).
   - Cottage missing section.

## Build Note
- Always pass `--join false --flatten false --instance false --palette false --simplify false --prune-attributes false` to `gltf-transform optimize` so `Door|...` nodes remain separate for the viewer's `app.doors` auto-opening system.
- Baseline `main @ 1647a3a` assets are cached at `/tmp/house_before.glb` and `/tmp/land_before.json` for fast before/after verification without rebuilding `main`.
