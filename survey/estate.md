# Estate: river, roads, front drive, front gate, title lines
Drawn by build/work/estate.py from build/geo/{osm,parcels}.json; shown by build/viewer/src/estate.js. Checked by `node work/walkestate.mjs`.

| Thing | Source | Confidence |
|---|---|---|
| Solid yellow line: the title the house stands in, 7.57 acres | Tailte Éireann, Cadastral Parcels Freehold (CC BY 4.0), read 29 Dec 2026 | Good to a few metres. A simplified copy, not the Land Registry map; no Irish registry map is a legal boundary |
| Dashed blue lines: 13 titles with neighbouring numbers, beside the house and along the front drive | same layer | The lines are real titles. **Who owns them is not known.** Those round the house and the house title add up to 19.8 acres, and the house's own website says about 20 acres remain with it. That fits; it proves nothing |
| Planning files | National Planning Application Database, both layers, searched within 900 m, 29 Dec 2026 | No application covers the house, so none gives a boundary. Council document 414014 is the golf club's shed, not this property |
| Coolboy Stream, River Derry, bridges | OpenStreetMap | Course good. Width, depth and bridge shapes are estimates; levels from 30 m-class heights, made to fall downstream |
| L3216, L7227, R749, golf club drive (asphalt) | OpenStreetMap; surface from street pictures and the aerial | Course good, widths estimated |
| Front drive (gravel) and front gate at (-817, -440) | OpenStreetMap, bend by the fairway retraced from the aerial; gate from street pictures of August 2026 | Gate placed to about 1 m; its sizes are estimates |
| Lanes round the house (`LANES` in land.py), 2 Jan 2027: the round drive goes on south-west through the wood to the front drive at (-220, 1); link past the turning place; way to the walled garden's gate | z19 aerial where the gravel shows, OpenStreetMap way 146734649 under the trees | +-1 m in the open, +-5 m under trees. That the link by the turning place carries gravel all along is read from two worn tracks |
| Tar path along the walled garden's south wall, carried on up its east wall to the gate | none | A guess, so that it meets something |
| Walled garden: walls, west arch (-549, 5.2), east gate (-440.3, 6.4), paths, plants | Wall lines from OpenStreetMap; arch and gates from the owner's photograph; plants and paths from the golf club's film seen from above | Positions good. Heights and widths estimated from the photograph; low planting under the walls and brick on the east wall's inside are a guess |
| Open view, garden gate to west front | the owner's photograph and request | `walkestate.mjs` fails if a wall, the ground or a tree crown reaches the line, either way |

To settle the boundary the owner can order the folio and title plan for the house and each blue title at landdirect.ie (account and fee needed), or look at the contract map from the 2021 purchase.
