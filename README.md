# Building heights and tree canopy in Laramie from public lidar

Building heights and a 1 m tree canopy map for the City of Laramie, Wyoming, made from the public USGS lidar point cloud flown in summer 2020. Each result is checked against an independent public dataset: building heights against Microsoft's modeled heights, and canopy against the national NLCD Tree Canopy Cover map.

Project page: https://sandy9687.github.io/projects/laramie-lidar-heights/

## Main results

| Result | Value |
|---|---|
| Lidar points read inside the city chips | 428 million, 5.5 per m² inside the city |
| Ground points vs USGS 1 m ground model | +0.002 m mean, 0.09 m standard deviation |
| Building outlines inside city limits | 10,156; 9,921 (98%) show a raised structure in the 2020 lidar |
| Median roof height | 4.1 m; 90% of buildings are under 6.4 m; 498 reach 15 m at their highest part |
| Microsoft modeled height minus lidar (7,021 buildings) | median −0.45 m; within 1 m for 65%, within 3 m for 96% |
| Microsoft minus lidar, by lidar height | −0.3 m under 6 m, −2.0 m at 6 to 10 m, −5.8 m at 10 to 15 m, −8.7 m above 15 m |
| Tree canopy at least 3 m tall | 4.6% of the city (4.0% to 5.4% across the sensitivity checks) |
| Canopy by block group (24 with at least 0.25 km² in the city) | 0.3% to 27.5%, median 5.9% |
| NLCD Tree Canopy Cover 2020 for the city | 1.8%; correlation with lidar 0.44 across 52,125 pixels of 30 m |

## Data

| Data | Source | Access |
|---|---|---|
| Lidar point cloud, QL2, flown 7 June to 15 September 2020 | USGS 3DEP work unit WY_SouthCentral_3_2020, USGS public lidar bucket on AWS (Entwine Point Tiles). The same point cloud is offered by the WyGISC Wyoming lidar portal, lidar.wygisc.org | Public, no account |
| 1 m bare-earth elevation model | USGS 3DEP staged products, project WY_SouthCentral_2020_D20 | Public, no account |
| Building outlines and modeled heights | Microsoft Global ML Building Footprints, release 2026-02-03 (ODbL) | Public, no account |
| Tree canopy cover 2020, 30 m | NLCD Tree Canopy Cover v2021-4, MRLC web coverage service | Public, no account |
| City limits and block groups | U.S. Census Bureau cartographic boundary files, 2024 | Public, no account |

## Run it

1. `pip install -r requirements.txt`
2. Run `laramie_lidar_heights.ipynb` from top to bottom. The first run downloads about 2.9 GB of lidar into `data/raw/` (about 30 minutes) and grids it (about 12 minutes). Later runs reuse the cached grids.
3. Serve the site folder (for example `python -m http.server` from the site root) and open `index.html`.

`ept_reader.py` is a small reader for the USGS Entwine Point Tile bucket, shared with the lidar cruise design project. PDAL is not needed.

## How it works

- **Chips.** The city is processed in 1 km squares, so only one square's points are in memory at a time. For each 1 m cell the notebook keeps the ground elevation, the highest point above ground, the number of points, the number at least 2 m above ground, and how many of those were not the last return of their pulse.
- **Heights.** Point height = elevation − USGS 1 m ground model. Noise classes 7 and 18 are dropped.
- **Buildings.** USGS classified this survey only into ground, noise and unclassified, so buildings come from Microsoft's outlines. Each building's height is the median of its 1 m surface heights inside the outline shrunk by 1 m. Outlines with a median under 2 m have no raised structure in the 2020 lidar and are counted, not given a height.
- **Trees.** A cell is canopy when it is at least 3 m tall, outside every outline grown by 1.5 m, and at least 44% of its high points (over the cell and its neighbors) were not the last return of their pulse. The 44% threshold is set from roof cells, so that only 5% of roof cells would pass it.
- **NLCD check.** Each 1 m cell is counted into the NLCD 30 m pixel it falls in, and only pixels fully inside the city are compared.

## Outputs

- `data/data.js`: buildings, block groups, city limits and summary for the web map; `data/canopy.png`: 4 m canopy picture in Web Mercator.
- `outputs/building_heights.csv`: every building with lidar median and 95th percentile height, Microsoft height, flag and UTM centroid.
- `outputs/blockgroup_canopy.csv`: canopy area and share for each block group.
- `outputs/summary.json` and `figures/`: maps and charts.

## Limits

- The lidar is from 2020; the building outlines are newer. Buildings built since are not measured, and tree changes since 2020 are not reflected.
- Buildings Microsoft missed appear as "other tall objects" or, rarely, as canopy. A tree over a roof counts as building.
- The see-through threshold lets a small share of solid objects through and can miss dense conifers. The sensitivity checks (2 m cutoff, 2% and 10% roof thresholds) move the city canopy figure between 4.0% and 5.4%.
- QL2 lidar has about 5.5 points per m², so 1 m detail on small trees and roof parts is uncertain.
- NLCD is modeled from 30 m satellite imagery and measures something slightly different from lidar canopy.
