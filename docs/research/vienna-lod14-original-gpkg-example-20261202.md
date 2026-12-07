<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# City of Vienna LOD1.4 example GeoPackage: original exposure preflight

- Existing candidate: `at.wien.baukoerper-lod14` in the [Europe building-validation inventory](../../landscape/sources-europe-building-validation-context.json). No duplicate candidate or admission-manifest changes.
- Official [sample downloads](https://www.wien.gv.at/stadtplanung/baukoerpermodell-daten-beziehen), [product information](https://www.wien.gv.at/stadtplanung/baukoerpermodell-produktinformation), and [sample ZIP](https://www.wien.gv.at/downloads/ma41/bkm-gp.zip). Provider attribution required: **Datenquelle: Stadt Wien - data.wien.gv.at** ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The linked ZIP is the provider's example, not their complete citywide product.
- Direct original sample acquired 2026-12-02: HTTP 200; ZIP 198,162 bytes, SHA-256 `0d2bf8b810e528dd9d8e152be83fab4ebdb5b5300a6ea001ed769bddd0bb71eb`; single 696,320-byte GPKG, SHA-256 `41118d9ec9be080360d46379d7dd3ce8177d869ad08faab036d3cd448a84a551`. Raw bytes were not published.

## Original sample findings

| Check | Result |
| --- | ---: |
| Feature parts | 1,249 |
| Structurally checked closed XY Polygon records with positive area | 1,249 |
| CRS declared in layer and geometry headers | EPSG:31256 |
| Distinct non-null source building keys (all classes) | 181 |
| Class 11 (`Gebäude`) part rows / distinct non-null keys | 957 / 175 |
| Distinct source surface keys | 1,245 |
| Non-null upper / lower elevations | 1,227 / 253 |

The layer advertises generic `GEOMETRY` with optional Z/M; the inspected sample contains 2D Polygon WKB variants. The class counts are 11:957, 12:237, 13:27, 14:3, 82:2, 83:1, 84:2 and 86:20. The published product models heights by building sub-area. The original sample disproves one-feature-equals-one-building: even class 11 repeats building keys. Direct feature counts, area sums and height differences are therefore not insured-building counts, deduplicated footprints or model height inputs. Coverage, temporal fitness, per-building union/topology, exact ground-footprint relation and independently validated height semantics remain open. No policy data, replacement values, database writes or model admission.

## Independent topology and native-CRS aggregation check

A second direct replay of the same pinned bytes evaluated only class 11 with GEOS 3.13.1 (CAPI 1.19.2). Using the native XY WKB, `GEOSisValid_r` accepted 955 of 957 parts and rejected two. Each invalid part belonged to a different source building key; each whole key was quarantined (no repair or partial geometry use). The remaining 173 keys yielded 155 valid Polygon unions and 18 valid MultiPolygon unions using `GEOSUnion_r`. Across those keys, part-sum and union-sum area both round to 110,756.834470 m²; no key had within-key overlap above a 0.000001 m² absolute tolerance. This does not test overlaps **between** separate keys. Neither raw geometries nor IDs or coordinates were saved or emitted. The stdlib runner below remains the repeatable structural stage; it does not claim that its 1,249 finite closed polygons are all topologically valid.

This demonstrates a usable aggregation method on one official bounded example, **not** a citywide building count or admission as insured ground footprints. Verify source vintage/alignment and the ground-footprint meaning of class 11, and add independent controlled topology/dissolve tests before expanding to additional tiles. Do not use this sample for individual insurance decisions.

## Reproduce

Download only the small provider example in a temporary local directory; keep the archive outside Git. Then run:

```sh
python3 -m research_runners.vienna_lod14_gpkg_example_v0 /path/to/bkm-gp.zip
python3 -m unittest tests.test_vienna_lod14_gpkg_example_v0
```

The runner accepts only the pinned ZIP and GPKG, reads SQLite in memory with its schema untrusted and query-only, validates the bounded binary Polygon profile and prints aggregates. This is not a general GeoPackage validator or an independent topology check.

## Same-sheet city LOD0.4 companion, not ground truth

The [city download page](https://www.wien.gv.at/stadtplanung/baukoerpermodell-daten-beziehen)
labels the [LOD0.4 download example](https://www.wien.gv.at/downloads/ma41/bkm.zip)
as base data from the FMZK. The anonymous original ZIP returned HTTP 200,
202,119 bytes, SHA-256 `16be78a87a892073d906dc055972fb96c4dd87f735126bac53194749cb97855a`,
with four members `103082_bkm.{dbf,prj,shp,shx}`. The example is the
same sheet 103-082 as the original GeoPackage above. Member timestamps
are 31 December 2024 (Shapefile) and 10 December 2024 (GeoPackage).
These are packaging/modification dates, not building observation dates.
This comparison does not imply alignment with the city's rolling 2026 FMZK.

The [city FMZK attribute dictionary](https://www.wien.gv.at/pdf/ma41/fmzk-attribute-wertebereiche.pdf)
defines class 11 as building, not a feature-to-building bijection.
`BW_GEB_ID` is an address code grouping associated building surfaces; it
is not a demonstrated unique legal building ID. The
[city cross-section](https://www.wien.gv.at/pdf/ma41/fmzk-abgrenzung.pdf)
documents differing treatment of stacked uses and overbuilds; neither
geometry nor the combined class 11 and 12 is an automatic insured ground footprint.

The exact read-only comparison (GDAL 3.10.3, both original ZIPs) found
1,249 rows in each file with identical class counts, including 957 class-11
rows per file. The class-11 composite key sets match. Four composite
`(FMZK_ID, BW_GEB_ID)` keys are duplicated in each file and were excluded
rather than paired by order; the remaining **949 one-to-one pairs** all
agree on `KLASSE_SUB`. Maximum absolute native-coordinate area difference
is approximately 0.000007675 square units, sum 0.000150321 square units,
and maximum envelope-coordinate difference is 0.007676270 units.
These are **native-coordinate diagnostics**, not coordinate equality or
measured spatial accuracy. The GeoPackage declares EPSG:31256; the
Shapefile has no EPSG authority. Both have metre coordinate units and
near-equivalent projection parameters, but their inverse flattening
differs and GDAL does not consider the CRSs equivalent. No reprojection,
geometry repair, independent ground truth or source admission.

With previously downloaded exact examples, run Python with GDAL bindings:

```sh
python -m research_runners.vienna_class11_companion_v0 \\
  --gpkg-zip /private/bkm-gp.zip --shp-zip /private/bkm.zip
python -m unittest tests.test_vienna_class11_companion_v0
```

Datenquelle: Stadt Wien - data.wien.gv.at. No provider geometries or
identifiers are committed or printed. Before cross-source overlay verify
the actual geodetic transformation; before treating dissolved parts as
physical exposure validate the geometry against independent, date-matched
ground truth.

## Companion comparison topology guard (2026-12-07)

The companion runner now requires XY polygon geometry and an available GEOS
engine. It records counts of invalid-topology singleton pairs and of valid
pairs with identical or different native WKB hashes (no hashes or coordinates
are emitted). The original area and envelope diagnostics remain available for
all singleton pairs; they are not topology checks. Invalid pairs are excluded
from the WKB identity counts, not repaired. Different WKB may reflect ring
order or serialization, not distinct footprints. Identical native WKB is not
proof of physical equivalence when CRS definitions differ. These new counts
have not yet been replayed on the pinned original ZIPs; synthetic tests do not
establish them. No source or model admission follows.
