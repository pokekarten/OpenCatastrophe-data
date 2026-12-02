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
