# Coollattin House model

| File | Use |
|---|---|
| `Open viewer.command` | Double-click to explore in Chrome. If macOS blocks it, right-click, then Open. |
| `Coollattin.step` | Fusion 360: File > Open > from my computer. Components: wing > floor / roof > element. |
| `Coollattin.blend` | Blender: same layers, textures packed, house plus ground surface. Trees, garden walls and distant hills are in the viewer only. |
| `room_schedule.csv` | 187 rooms: area, volume, external wall, windows. |
| `comparisons/` | Photograph and model from the same solved camera. |
| `source/build.sh` | Rebuilds everything above from the PDFs in `floorplans/`. |

## Check on site before relying on dimensions
- **Scale.** The three floorplans disagree with each other. Dimensions printed on Floor 1 are about 14% too long and Floor 2 about 7%; Floor 3 agrees with satellite imagery. The model uses the Floor 3 scale: the Main House south front is 23.82 m between outside faces. Tape that one length. If it differs, scale everything by (measured / 23.82).
- **Heights are estimates** from photographs: storey levels, ceilings, sills, roofs, chimneys. The plans carry none.
- Window count per room comes from the plans. 8 of 180 external openings could not be tied to a coded room: 1 East Wing L1, 1 Middle Yard L1, 5 Middle Yard L2, 1 Main House L3.
- Wall construction, floor build-ups and hidden voids are unknown. Slabs are nominal 0.3 m.
- Secondary stairs, the interior finishes, mouldings and door leaves are representative.
- Grounds: open 30 m-class elevation data, hand-graded round the house. Tree positions come from imagery; species and sizes are approximate. Fields beyond the estate are invented on real hills.

Model axes: metres, x east along the south front, y north, z = 0 at Main House level 1. The house is turned about 18.7 degrees from true north; the viewer's sun study allows for this.

## Rebuilding
Run `source/build.sh` in Terminal (about a minute; the first run also downloads its tools). It needs Blender, Chrome, Node and uv. Working files go in `~/Library/Caches/coollattin-build`, which is safe to delete. It overwrites the model files here, so save your own Blender or Fusion edits under another name.
- Scale: `S1` at the top of `source/work/geom.py`. New S1 = 8.965 x 23.82 / measured front in metres.
- Storey heights: `LV` in `source/work/model.py`.
- `source/geo/sat*.png` is Esri satellite imagery, private reference only.

After changing scale or heights, the photo-matching points in `pnp.py` and the hand-graded ground in `land.py` also need checking.

## Sources and licences
Golf course, woods, paths, walled garden: (c) OpenStreetMap contributors, ODbL. Elevation: AWS Terrain Tiles. Textures and sky: Poly Haven, CC0. Viewer: three.js and three-mesh-bvh, MIT.
Photographs in `comparisons/` and `viewer/compare/` include frames from a YouTube film (Gary Quinn) and a photograph from The Irish Aesthete: private reference only, do not publish.
