# The old networks — utilities inventory and repurposing plan

Gabriel's direction (2026-12-15): add all the utilities across all maps,
sourced from the Canada mapping programme's repos/catalogue, then plan
repurposing them for the game.

## What was surveyed

The funnel catalogue (`catalog-map.json.gz`, 75,967 sources) holds 22,648
utility-category layers. Honest constraint: the great majority are flagged
`distributionRestricted` (municipal ArcGIS services registered for internal
risk analysis, not redistribution) and were **not** used. Unrestricted
utility layers intersecting region bboxes exist only for the Fraser-valley
regions (Coquitlam, Port Coquitlam, New Westminster, White Rock — Open
Government Licences). Hosted/converted utility GeoJSON in CONSULTING* repos
is Edmonton/Calgary/Montreal — no region overlap. US regions have almost no
unrestricted catalogue utility layers (WA 6, OR 9, AK/NV/ID 0).

So coverage is two-layered, provenance recorded per file:

1. **OpenStreetMap (ODbL 1.0)** — the same source as the region skeletons:
   power lines/cables, pipelines by substance, substations, plants, towers,
   poles, masts, water towers/tanks, dams, water/wastewater works. All 25
   regions.
2. **Catalogue municipal ArcGIS (OGL)** — water/sewer/storm/fibre/streetlight
   networks for washhouse-row and rushlight-fen, queried live by bbox.

Baked by `tools/bake_utilities.py` into `data/regions/<slug>-utilities.json`
(lines + points, typed power/gas/water/sewer/telecom/other, local metres,
Douglas-Peucker simplified, **≤400 KB per region**, poles dropped first if
over budget). Rendered in `world.js` v71 with the region stream, LOD-culled
at 90 km like buildings — nothing loads at world zoom.

## Inventory

| Region | KB | Lines | Points | power | gas | water | sewer | telecom | other | Catalogue layers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| anchor-field | 134 | 353 | 2599 | 2881 | 0 | 14 | 2 | 31 | 24 | 0 |
| blind-serai | 63 | 24 | 1370 | 1377 | 0 | 3 | 3 | 5 | 6 | 0 |
| cairnmarket | 4 | 3 | 82 | 82 | 0 | 1 | 0 | 2 | 0 | 0 |
| cinderward | 89 | 150 | 1534 | 1642 | 6 | 7 | 2 | 20 | 7 | 0 |
| court-common | 13 | 31 | 172 | 196 | 4 | 2 | 0 | 0 | 1 | 0 |
| dunmire-ferry | 6 | 15 | 77 | 71 | 0 | 14 | 1 | 6 | 0 | 0 |
| ebb-strand | 5 | 10 | 57 | 34 | 4 | 9 | 2 | 17 | 1 | 0 |
| far-mile | 54 | 37 | 765 | 788 | 6 | 4 | 1 | 2 | 1 | 0 |
| gloamharbor | 16 | 32 | 171 | 167 | 4 | 8 | 2 | 18 | 4 | 0 |
| hollow-abbey | 32 | 29 | 411 | 419 | 4 | 10 | 1 | 5 | 1 | 0 |
| howe-sound | 78 | 84 | 1451 | 1475 | 2 | 10 | 2 | 40 | 6 | 0 |
| innermost-village | 15 | 8 | 265 | 262 | 0 | 8 | 2 | 1 | 0 | 0 |
| last-bed | 52 | 49 | 652 | 674 | 5 | 6 | 2 | 9 | 5 | 0 |
| mirror-salt | 11 | 4 | 248 | 236 | 0 | 0 | 0 | 16 | 0 | 0 |
| ninth-mile | 39 | 12 | 552 | 558 | 1 | 2 | 0 | 1 | 2 | 0 |
| pale-measure | 125 | 376 | 2198 | 2416 | 5 | 63 | 2 | 68 | 20 | 0 |
| rime-lantern | 20 | 74 | 317 | 383 | 0 | 2 | 2 | 4 | 0 | 0 |
| rushlight-fen | 288 | 707 | 5841 | 6251 | 49 | 9 | 3 | 227 | 9 | 0 |
| salt-watch | 37 | 16 | 817 | 818 | 0 | 6 | 1 | 8 | 0 | 0 |
| sluice-chapel | 74 | 114 | 1645 | 1654 | 0 | 15 | 10 | 64 | 16 | 0 |
| smothered-kiln | 0 | 1 | 9 | 9 | 0 | 1 | 0 | 0 | 0 | 0 |
| unclaimed-fields | 117 | 70 | 2515 | 2555 | 0 | 18 | 2 | 9 | 1 | 0 |
| washhouse-row | 301 | 2317 | 2663 | 2674 | 47 | 1986 | 1 | 189 | 83 | 11 |
| white-meridian | 54 | 28 | 1179 | 1173 | 0 | 18 | 1 | 15 | 0 | 0 |
| white-wells | 28 | 31 | 558 | 580 | 0 | 2 | 0 | 7 | 0 | 0 |
| **total** | **1668** | **4575** | **28148** | **29375** | **137** | **2218** | **42** | **764** | **187** | |

## Gaps

- Municipal water/sewer/gas distribution exists in the catalogue for many
  BC towns but is distribution-restricted; only OGL municipalities were used.
- US regions: OSM power/pipeline coverage only; no unrestricted municipal
  water/sewer in the catalogue. Rural regions (Blind Serai, White Wells,
  Mirror-Salt, Unclaimed Fields) are genuinely sparse — a line, a mast,
  a tank. That sparseness is real and should stay.
- Gas distribution is barely mapped anywhere open; pipelines are mostly
  transmission. Sewer is catalogue-only (Fraser valley).

## Repurposing plan — the networks as world systems

Story-first: these are the old world's veins, still humming under the March.
No live copy ever names the real source; in-world names only.

| Real network | In-world | Systems |
|---|---|---|
| Power lines / cables | **Bell-wire** — Wardens of the Dusk Bell maintain it; where it hums, the dark keeps back | Safe corridors between towns; travel speed + no ambush on lit spans; cut spans = quest (repair escort), faction control flips corridor safety |
| Transmission towers / poles | **Wire-shrines** | Waypoints, climbing lookouts, map reveal radius; pole chains as breadcrumb navigation in fog |
| Substations | **Choir nodes** (Choir Beneath the Roots contests them) | Capture points: hold a node, its whole span lights; node wars between Wardens/Choir/Black Signal |
| Generating plants / dams | **First Light engines** (Synod of the First Light) / **Ebb gates** (Mothers of the Ebb) | Endgame objectives; dam release floods/drains a valley on a timer — world-state events |
| Gas pipelines | **Ember mains** (Hearthmere Roll, Porters of the Ember Gate) | Fuel economy: ember taps as currency sinks/sources; leaks = ember vents, hazard zones + rare crafting gas |
| Water mains / aqueduct lines | **The clear veins** (Keepers of the White Wells, Sisters of the Drowned Parish) | Settlement water state: cut vein = thirst, prices, unrest; wells/hydrants as refill + save-adjacent rest points |
| Water towers / tanks | **Cistern crowns** | Landmark navigation, sniper nests, water cache loot |
| Sewer / storm mains | **The under-roads** (Washhouse Kin, Company of Unclaimed Dead) | Dungeon layer under every Fraser town: entrances at manholes/catch basins, smuggling routes bypassing gates, things living below |
| Manholes / catch basins / valves / hydrants | **Iron mouths, wheel-shrines, red sentries** | Interactable points: valve wheels flood/drain under-road sections; hydrant burst = crowd-control tool in street fights |
| Telecom masts / fibre ducts | **Signal threads** (Black Signal, Rushlight Post, Far Mile Survey) | Fast-travel telegraph between held masts; message quests; fibre chambers as dead-drop loot caches |
| Streetlights | **Rushlights** (Rushlight Post) | Night safety radius in towns; relighting a street = repeatable civic quest, town morale |

### Faction ownership hooks

Each network type has a natural claimant (table above); a region's dominant
faction holds its local spans until contested. Ownership is visible: lit
bell-wire in Warden gold, Choir nodes root-grown, Black Signal threads
violet. The Saints↔Pit mirror gets twin networks — procession route lit,
Pit route dark, same wire.

### Gameplay loops

1. **Keep the lights on** — repair/escort along bell-wire spans; reward is
   the corridor itself staying safe for trade caravans (Blind Caravan pays).
2. **Node wars** — timed capture of substations/masts; flips region buffs
   (travel, prices, ambush rates) until retaken.
3. **Under-road runs** — sewer dungeons under washhouse-row/rushlight-fen
   first (densest real data), procedural dressing on real topology.
4. **Ember economy** — tap, haul, and defend ember mains; leaks as dynamic
   events. Ties Hearthmere Roll ledger to physical infrastructure.
5. **Thirst** — water-vein sabotage/repair drives settlement state in the
   White Wells / Ebb Strand hard country.

### Build order

1. ✅ Bake + render all regions (this pass).
2. Bell-wire corridors: span graph from power lines, lit/unlit state,
   ambush suppression on lit spans.
3. Node capture at substations + masts (points already typed).
4. Under-road entrances from sewer points in the two Fraser regions.
5. Ember/water settlement state; streetlight night radius.
