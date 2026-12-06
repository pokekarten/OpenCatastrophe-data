<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# JRC 2017 European residential flood vulnerability reference

The [Huizinga, de Moel and Szewczyk report (JRC105688, DOI 10.2760/16510)](https://publications.jrc.ec.europa.eu/repository/handle/JRC105688)
identifies a separate workbook and separates fractional damage functions
from monetary maximum damage. The [official report PDF](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC105688/global_flood_depth-damage_functions__10042017.pdf)
has 4,094,489 bytes and SHA-256
`f1e9f1b110ef52e77e3a83cdb23eff4a5ece0b67040de450712cd454771ef745`.
Its copyright page authorizes attributed reuse without distortion. The
[Commission reuse policy](https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng)
covers Commission-produced material subject to exclusions, including
third-party rights. This proof is limited to ephemeral, attributed
inspection of the original public workbook and evaluation of one
derived continental curve. It is not a blanket licence decision for
country maximum values, underlying surveys, workbook redistribution,
server automation or production use.

## Exact bounded original and replay

On 2 December 2026 an anonymous HTTPS request for the
[EC workbook](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC105688/copy_of_global_flood_depth-damage_functions__30102017.xlsx)
returned HTTP 200 without redirects, 517,723 bytes and the XLSX media type
(SHA-256 `5b944b59167e6cf5215885cccd99fae762c40a2e6c9f8d5b5d2afdad2cf5ddad`).
For a reproduction, obtain it explicitly using one bounded request and run
the local evaluator. No network mode, macros, spreadsheet calculation,
external linked content or raw rows in Git:

```sh
curl -fsS --max-time 20 --max-filesize 2000000 \
  'https://publications.jrc.ec.europa.eu/repository/bitstream/JRC105688/copy_of_global_flood_depth-damage_functions__30102017.xlsx' \
  -o /private/jrc-huizinga-2017.xlsx
python -m research_runners.jrc_huizinga_europe_residential_v0 \
  --workbook /private/jrc-huizinga-2017.xlsx --depth-m 0.75
```

The byte-pinned evaluator resolves the internal `Damage functions` worksheet
relationship and reads literal cells B4:C12 only after verifying the metre
header, `EUROPE` column, and residential class boundaries. Nine finite
depth/fraction knots span 0–6 m. Fractions are nondecreasing from 0 to 1.
At the illustrative explicit input of 0.75 m the local linear evaluation
returns 0.325 of the reference maximum. No maxima, fixed asset value,
uncertainty estimate or policy information is loaded. It rejects
extrapolation rather than mapping out-of-scope water levels to saturation.

This is a usable **deterministic sensitivity reference** for Europe-wide
residential depth/damage assumptions, not an observed local vulnerability
estimate. Individual scenario application still needs an independently
validated depth reference at the asset, occupancy/structure applicability,
local vulnerability evidence with uncertainty, and a separately justified
maximum damage/value scope if attempting economic loss. Nothing here links
unverified depth units (including the current Strunde sample) to the curve,
assigns a return period, produces an insured loss or admits a model input.

## Batch research interface and applicability boundaries

The `evaluate_model_depths` function accepts unique, nonempty,
non-whitespace-padded asset identifiers and explicit metre-valued depths.
It rejects missing, nonnumeric, nonfinite and out-of-domain values,
including oversized integers, rather than silently clipping or imputing.
It returns dimensionless reference fractions only.

The [documented scientific review](https://github.com/pokekarten/OpenCatastrophe-data/pull/1838#issuecomment-7361621907)
identifies Huizinga (2007) as the European lineage and points to Appendix F
of JRC105688: the residential damage basis includes contents/inventory,
and the report distinguishes Germany from its generic other-country
curve. The workbook EUROPE reference is therefore not a Germany-specific
or structure-only damage function. Do not multiply by building-only TIV
or add a separate contents curve without reconciling the damage basis.
The report and workbook share lineage; their agreement is not independent
validation. Callers must separately establish compatible local depth
datum and residential applicability. Metres alone are insufficient.

The negative regression tests are synthetic. At the time this batch adapter
was introduced, the original workbook had not been reacquired or replayed
through it. A later [original-data replay receipt (4 December 2026)](https://github.com/pokekarten/OpenCatastrophe-data/pull/1838#issuecomment-7399040275)
reports a bounded reacquisition with the pinned byte length and SHA-256,
execution of the batch adapter, an independent openpyxl comparison of all
nine knots, four rational interpolation probes and ten focused tests. The
receipt also identifies a derived research sample by SHA-256
`0228211653c283c9f16b0c745ae9496645a524349e8ed4adff0db93e18e8563d`.
This document cites that separately reported execution; it does not claim
an additional independent replay here. No model admission, licensing
expansion, raw-data publication or monetary loss estimate follows.

## Replaying the pinned original through the batch adapter

With the previously acquired original XLSX available outside Git, run:

```sh
python -m research_runners.jrc_huizinga_europe_residential_v0 --workbook /private/jrc-huizinga-2017.xlsx --batch-replay
```

This checks the exact workbook identity before evaluating three synthetic
asset depths (0, 0.75 and 6 m), compares the resulting fractions with the
documented reference values, and exits nonzero on disagreement.
The JSON output includes the original SHA-256, source identity, region,
domain, batch records and explicit non-admission flags. No new external
data are stored in Git. These synthetic identities are not exposure data.
The command and its synthetic positive and negative regression controls
do not establish that the original batch replay has already been executed.

## Local input for a second research source

The CLI also accepts `--depth-batch path/to/depths.json`. This offline
interface requires the explicit depth reference and residential class;
it does not infer a building's occupancy or convert elevations to depths.
Input is capped at 1,000,000 bytes and 10,000 rows. The result binds the
input byte hash and the original workbook hash, with no monetary values.

```json
{
  "schema": "jrc-residential-depth-batch-v1",
  "asset_class": "residential_buildings",
  "depth_reference": "water_depth_above_local_ground",
  "records": [
    {"asset_id": "fictional-example", "depth": 0.75, "unit": "m"}
  ]
}
```

```sh
python -m research_runners.jrc_huizinga_europe_residential_v0 \
  --workbook /private/jrc-huizinga-2017.xlsx --depth-batch depths.json
```

An offline research replay used one previously verified 16 × 16 paired
Ahr 2021 maximum-depth tile ([GFZ source, DOI 10.5880/GFZ.4.4.2021.005](https://doi.org/10.5880/GFZ.4.4.2021.005);
Heiko Apel, GFZ Data Services, CC BY 4.0; see [qualification PR #1843](https://github.com/pokekarten/OpenCatastrophe-data/pull/1843)).
Each native depth was converted from the verified integer-mm representation
to metres, without resampling. The same 256 fictional residential
receptors were assumed at model ground level for both simulations.
The mean reference fraction was 0.187335546875 for the forecast forcing
and 0.2718943359375 for the retrospectively corrected forcing. The paired
fractions increased at 179 receptors, were unchanged at 77 and did not
decrease at any receptor. An independent workbook reader and decimal
interpolator agreed on all 512 evaluations to less than 1e-15.

This deliberately selected diagnostic window is not representative of the
Ahr valley. The receptors are not real buildings, no first-floor heights
are known, and the corrected simulation is not an independent forecast.
Neither the output fractions nor their differences are observed damage,
monetary or insured loss, or an approval for operational model input.

## Partial-identification check using stored research samples (6 December 2026)

A read-only Neon replay of `research.source_sample_v0`, sample IDs 143
(GFZ normalized paired tile) and 152 (four **derived** JRC evaluations),
cannot verify the nine original JRC knots. Instead, it bounds the range
of possible mean reference fractions under the documented monotone,
piecewise-linear nine-knot grid, exact reported midpoint ratios and
fixed 0/1 endpoints. No original workbook values are reconstructed or
asserted. This is a mathematical identifiability range, not a confidence
interval or physical-model uncertainty estimate.

The SQL below aggregates interpolation weights from all 512 stored
integer-mm depths without exporting raw cell values. Each lane returned
256 in-domain depths. The GFZ tile is a deliberately selected diagnostic
window, not an observed exposure population.

```sql
WITH s AS (
  SELECT sample_json::jsonb j
  FROM research.source_sample_v0 WHERE sample_id=143
), d AS (
  SELECT lane, (v.value #>> '{}')::int AS mm
  FROM s CROSS JOIN LATERAL
    (VALUES ('forecast',j->'values'->'forecast'),
            ('corrected',j->'values'->'corrected_forecast')) l(lane,arr)
  CROSS JOIN LATERAL jsonb_array_elements(arr) r
  CROSS JOIN LATERAL jsonb_array_elements(r.value) v
), g AS (
  SELECT * FROM (VALUES (0,500),(500,1000),(1000,1500),
    (1500,2000),(2000,3000),(3000,4000),(4000,5000),(5000,6000)) a(lo,hi)
)
SELECT lane,lo,hi,count(*) n,sum(mm-lo) right_numerator,
       sum(hi-mm) left_numerator,min(mm) min_mm,max(mm) max_mm
FROM d JOIN g ON mm>=lo AND (mm<hi OR (hi=6000 AND mm=hi))
GROUP BY lane,lo,hi ORDER BY lane,lo;
```

The independent local exact-rational calculation enumerated all
intersections of three active constraints in the following bounded
three-dimensional polytope, retaining feasible vertices only.
Let x, y, z denote hypothetical fractions at 1.5, 2 and 4 m.
The four stored midpoint constraints and monotonicity imply
x >= 2/5, x <= y, y <= 27/40, y+z >= 27/20, and
4/5 <= z <= 9/10. Each of the eight feasible vertices satisfies all
four stored evaluations and all nine monotone-knot constraints.

Reproducible compact calculation from aggregate weights (not raw data):

```python
from fractions import Fraction as F
from itertools import combinations

rows = {
    "forecast": [(0,172,5689,80311),(1,11,2776,2724),
                 (2,14,3533,3467),(3,24,6302,5698),(4,35,6424,28576)],
    "corrected": [(0,147,20973,52527),(1,27,3700,9800),
                  (2,9,2311,2189),(3,16,3955,4045),(4,57,28035,28965)],
}
widths = (500,500,500,500,1000,1000,1000,1000)
constraints = [
    ((-1,0,0),F(-2,5)), ((1,-1,0),F(0)),
    ((0,1,0),F(27,40)), ((0,-1,-1),F(-27,20)),
    ((0,0,1),F(9,10)), ((0,0,-1),F(-4,5)),
]
def solve(equalities):
    m = [[F(a) for a in v]+[b] for v,b in equalities]
    for i in range(3):
        pivot = next((j for j in range(i,3) if m[j][i]),None)
        if pivot is None:
            return None
        m[i],m[pivot] = m[pivot],m[i]
        d = m[i][i]
        m[i] = [a/d for a in m[i]]
        for j in range(3):
            if i != j:
                d = m[j][i]
                m[j] = [a-d*b for a,b in zip(m[j],m[i])]
    return tuple(r[-1] for r in m)
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))
vertices = set()
for c in combinations(constraints,3):
    v = solve(c)
    if v is not None and all(dot(a,v)<=b for a,b in constraints):
        vertices.add(v)
assert len(vertices)==8
def knots(v):
    x,y,z = v
    k = (F(0),F(1,4),F(2,5),x,y,F(27,20)-y,z,F(9,5)-z,F(1))
    assert all(a<=b for a,b in zip(k,k[1:]))
    assert tuple((k[i]+k[i+1])/2 for i in (0,1,4,6)) == (
        F(1,8),F(13,40),F(27,40),F(9,10))
    return k
def weights(data):
    w = [F(0)]*9
    assert sum(r[1] for r in data)==256
    for i,n,right,left in data:
        assert right+left==n*widths[i]
        w[i] += F(left,widths[i]*256)
        w[i+1] += F(right,widths[i]*256)
    assert sum(w)==1
    return w
wf,wc = map(weights,(rows["forecast"],rows["corrected"]))
wd = [c-f for f,c in zip(wf,wc)]
for label,w,previous in [
    ("forecast",wf,F("0.187335546875")),
    ("corrected",wc,F("0.2718943359375")),
    ("paired difference",wd,F("0.0845587890625")),
]:
    vals = [dot(w,knots(v)) for v in vertices]
    lo,hi = min(vals),max(vals)
    assert lo<=previous<=hi
    print(label,lo,hi,float(lo),float(hi))
```

Local execution of the equivalent exact-rational calculation passed the
weight, monotonicity, midpoint and prior-result containment checks:

| Mean reference fraction | Lower | Upper |
| --- | ---: | ---: |
| Forecast | 0.159758984375 | 0.2101384765625 |
| Corrected | 0.2617490234375 | 0.2831740234375 |
| Corrected minus forecast (same curve) | 0.073035546875 | 0.1019900390625 |

The paired difference is positive for every compatible curve, but its
exact magnitude is not identified by the stored evaluations. The prior
reported full-workbook replay difference 0.0845587890625 lies inside the
range; this does not independently reproduce that exact value.
The bounds are exact for the stated assumptions, not for arbitrary
vulnerability curves, real assets, observed flood depths or insured losses.
No new provider bytes, Neon writes, licensing expansion, independent
local validation or model admission. The JRC raw-knot original-sample
gate remains blocked by the documented rights scope and missing local
workbook. Next causal gate: explicitly authorized ephemeral original
workbook replay, then independent local calibration and permissible
original-sample persistence if separately established.

The exact preceding code head `da13f66417bccacc7a5fdc93000e3e321c32957f`
had successful [CI](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47656236763)
(11 successful jobs, one skipped, no artifacts) and
[BLD4](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47656236773).
These runs do not establish original-data acquisition or approval.

## Independent paired-depth integrity check (6 December 2026)

A second, read-only Neon SQL check directly paired the two original-derived
GFZ tile arrays by **both** row and column ordinality, rather than relying
on separately aggregated marginal histograms. This is important: marginal
histograms cannot establish which receptor became wetter. It produced
256 distinct paired cells; 179 corrected depths greater than forecast,
77 equal and **zero lower**. Forecast range: 0–2436 mm; corrected:
0–2893 mm. The array values are the existing stored GFZ normalized
integer-mm research sample #143; this is **not** a fresh provider download.
No source sample was written or reclassified.

```sql
WITH s AS (
  SELECT sample_json::jsonb AS j
  FROM research.source_sample_v0 WHERE sample_id=143
), f AS (
  SELECT r.ord AS row_n, c.ord AS col_n,
         (c.value #>> '{}')::int AS mm
  FROM s
  CROSS JOIN LATERAL
    jsonb_array_elements(j->'values'->'forecast')
    WITH ORDINALITY r(value,ord)
  CROSS JOIN LATERAL
    jsonb_array_elements(r.value) WITH ORDINALITY c(value,ord)
), k AS (
  SELECT r.ord AS row_n, c.ord AS col_n,
         (c.value #>> '{}')::int AS mm
  FROM s
  CROSS JOIN LATERAL
    jsonb_array_elements(j->'values'->'corrected_forecast')
    WITH ORDINALITY r(value,ord)
  CROSS JOIN LATERAL
    jsonb_array_elements(r.value) WITH ORDINALITY c(value,ord)
)
SELECT count(*) AS joined,
       count(DISTINCT (f.row_n,f.col_n)) AS distinct_cells,
       count(*) FILTER (WHERE k.mm>f.mm) AS increased,
       count(*) FILTER (WHERE k.mm=f.mm) AS unchanged,
       count(*) FILTER (WHERE k.mm<f.mm) AS decreased,
       min(f.mm) AS forecast_min_mm,
       max(f.mm) AS forecast_max_mm,
       min(k.mm) AS corrected_min_mm,
       max(k.mm) AS corrected_max_mm
FROM f JOIN k USING(row_n,col_n);
```

This supports the **direction** of the reference-fraction comparison
for every monotone vulnerability curve at these paired modelled depths.
It does not prove that every increased depth has a *strictly* increased
damage fraction: a monotone curve can have flat segments. It also does
not establish flood observations, real building identities, independent
validation, or actual insured losses. For scientific gatekeeping, the
paired depth QC and the exact-rational partial-identification bounds
above are distinct evidence, not two independent original-data sources.

The preceding code head `1e7d9795ca3b981d8f174b834faeff2f8f80590d`
passed [CI](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47668172772)
and [BLD4](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47668172834).
Those checks do not replace the missing original JRC nine-knot sample
or the licensing and independent-validation gates.

## Independent stored-array shape and unit-domain gate (6 December 2026)

Read-only SQL on the designated Neon project `insurance-risk-core`,
`research.source_sample_v0` sample ID 143 checked the stored arrays
**before** interpreting the 256 paired cells as a rectangular spatial tile.
Both lanes have exactly 16 rows, each with 16 columns, 256 scalar JSON
numbers, zero nonnumeric values, zero non-integer textual representations
and nonnegative integer-mm ranges (forecast 0–2436; corrected 0–2893).
This verifies the persisted **normalized** sample's shape and numeric
domain, not its source-byte identity or the original provider raster.

```sql
WITH s AS (
  SELECT sample_json::jsonb j
  FROM research.source_sample_v0 WHERE sample_id=143
), a AS (
  SELECT lane,arr FROM s CROSS JOIN LATERAL
  (VALUES ('forecast',j->'values'->'forecast'),
          ('corrected',j->'values'->'corrected_forecast')) q(lane,arr)
), rows AS (
  SELECT lane,r.ordinality AS row_n,r.value AS row_json
  FROM a CROSS JOIN LATERAL
       jsonb_array_elements(arr) WITH ORDINALITY r(value,ordinality)
), cells AS (
  SELECT lane,row_n,c.ordinality AS col_n,c.value AS val
  FROM rows CROSS JOIN LATERAL
       jsonb_array_elements(row_json) WITH ORDINALITY c(value,ordinality)
)
SELECT lane,
       (SELECT jsonb_array_length(arr) FROM a aa
        WHERE aa.lane=cells.lane) AS nrows,
       count(DISTINCT row_n) AS observed_rows,
       min((SELECT jsonb_array_length(row_json) FROM rows rr
            WHERE rr.lane=cells.lane AND rr.row_n=cells.row_n)) AS min_cols,
       max((SELECT jsonb_array_length(row_json) FROM rows rr
            WHERE rr.lane=cells.lane AND rr.row_n=cells.row_n)) AS max_cols,
       count(*) AS cells,
       count(*) FILTER (WHERE jsonb_typeof(val)<>'number') AS nonnumeric,
       count(*) FILTER (WHERE (val #>> '{}') !~ '^[0-9]+$')
           AS noninteger_text,
       min((val #>> '{}')::int) AS min_mm,
       max((val #>> '{}')::int) AS max_mm
FROM cells GROUP BY lane ORDER BY lane;
```

| Lane | Rows | Min/max columns | Cells | Non-numeric | Non-integer text | Range (mm) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| forecast | 16 | 16/16 | 256 | 0 | 0 | 0–2436 |
| corrected | 16 | 16/16 | 256 | 0 | 0 | 0–2893 |

The query is intended for this already-verified bounded research sample.
It does not prove that the original GFZ raster is 16 × 16, nor that the
modelled water depth has an independently validated local ground datum.
It does not establish a JRC raw-knot sample. Reproduction requires read
access to the named Neon table; no database mutation was performed.
The next scientific gate is rights-safe reacquisition of the pinned GFZ
source tile and JRC original workbook, byte-hash validation, then a
full original-to-normalized-to-reference-model replay with an independent
observation/holdout. Retain `research-only` until those gates and
commercial/model/redistribution rights are independently satisfied.

## Neon source-sample semantic admission check (6 December 2026, 20:37 CET)

Read-only SQL on the live `insurance-risk-core` Neon project
(`research.source_sample_v0`) confirms **one** row for
`ec.jrc.huizinga.flood-depth-damage.2017`, ID **152**. The stored
`sample_kind` is `geospatial_preview`, but the actual payload is an
array of **four derived interpolation evaluations** and contains **no**
`original_knots` field. The kind label therefore must not be used as
evidence of geospatial original bytes or nine native JRC curve knots.
The current row explicitly has `research_only=true`,
`model_input_approved=false`, and
`source_byte_persistence_authorized=false`.

Reproduction (read-only; returns exactly one row in this execution):

```sql
SELECT sample_id, source_id, sample_kind, research_only,
       model_input_approved, source_byte_persistence_authorized,
       jsonb_typeof(sample_json::jsonb->'evaluations') AS evaluations_type,
       CASE WHEN jsonb_typeof(sample_json::jsonb->'evaluations')='array'
            THEN jsonb_array_length(sample_json::jsonb->'evaluations')
       END AS evaluation_count,
       sample_json::jsonb ? 'original_knots' AS has_original_knots
FROM research.source_sample_v0
WHERE source_id='ec.jrc.huizinga.flood-depth-damage.2017'
ORDER BY sample_id;
```

Observed: `152 | geospatial_preview | true | false | false |
array | 4 | false`. This is a **sample-classification mismatch**,
not a new original-data acquisition or independent validation.
No database update was attempted: correcting an existing shared
classification must be coordinated with the sample registry owner
without overwriting another slot's row or weakening rights gates.
Source status remains **research-only / not admitted**. The next
scientific test is a rights-safe byte-pinned original workbook replay
against independently validated local depth and residential damage
basis, followed by separate commercial/model/redistribution rights
assessment. The exact preceding PR head
`ae4f59f779e05bcf7c6201b5dc1a4139c9f2c075` passed
[CI](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47686510110)
and [BLD4](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47686510127);
those workflows do not resolve this sample admission gate.

## Live Neon-to-regression-fixture equality gate (6 December 2026, 21:36 CET)

A fresh **read-only** SQL comparison against `insurance-risk-core`,
`research.source_sample_v0` ID 143 compared all ten depth-bin aggregate
rows directly with the exact constants in
`tests/test_jrc_partial_identification_v0.py` at commit
`10a6aa2137dec22183a9296c0aa88af2ec3fa6d0`. Unlike a standalone
offline unit test, this detects whether the persisted normalized GFZ tile
has drifted away from the test fixture.

```sql
WITH s AS (
 SELECT sample_json::jsonb j FROM research.source_sample_v0 WHERE sample_id=143
), d AS (
 SELECT lane,(v.value #>> '{}')::int mm FROM s
 CROSS JOIN LATERAL (VALUES
 ('forecast',j->'values'->'forecast'),
 ('corrected',j->'values'->'corrected_forecast')) l(lane,arr)
 CROSS JOIN LATERAL jsonb_array_elements(arr) r
 CROSS JOIN LATERAL jsonb_array_elements(r.value) v
), g AS (
 SELECT * FROM (VALUES (0,500),(500,1000),(1000,1500),
 (1500,2000),(2000,3000),(3000,4000),(4000,5000),
 (5000,6000)) a(lo,hi)
), actual AS (
 SELECT lane,lo,count(*)::int n,sum(mm-lo)::bigint right_numerator,
 sum(hi-mm)::bigint left_numerator
 FROM d JOIN g ON mm>=lo AND (mm<hi OR (hi=6000 AND mm=hi))
 GROUP BY lane,lo
), expected(lane,lo,n,right_numerator,left_numerator) AS (
 VALUES
 ('forecast',0,172,5689::bigint,80311::bigint),
 ('forecast',500,11,2776,2724),('forecast',1000,14,3533,3467),
 ('forecast',1500,24,6302,5698),('forecast',2000,35,6424,28576),
 ('corrected',0,147,20973,52527),
 ('corrected',500,27,3700,9800),('corrected',1000,9,2311,2189),
 ('corrected',1500,16,3955,4045),('corrected',2000,57,28035,28965)
), mismatch AS (
 SELECT coalesce(a.lane,e.lane) lane,coalesce(a.lo,e.lo) lo
 FROM actual a FULL JOIN expected e USING(lane,lo)
 WHERE a.lane IS NULL OR e.lane IS NULL
 OR (a.n,a.right_numerator,a.left_numerator)
 IS DISTINCT FROM (e.n,e.right_numerator,e.left_numerator)
)
SELECT (SELECT count(*) FROM actual) actual_bins,
 (SELECT count(*) FROM expected) expected_bins,
 (SELECT count(*) FROM mismatch) mismatches,
 (SELECT sum(n) FROM actual WHERE lane='forecast') forecast_cells,
 (SELECT sum(n) FROM actual WHERE lane='corrected') corrected_cells;
```

**Executed result:** `actual_bins=10`, `expected_bins=10`,
`mismatches=0`, `forecast_cells=256`,
`corrected_cells=256`. Thus the test's aggregate coefficients
are **currently identical to the stored normalized sample**.
This does not independently verify GFZ provider bytes, the selection
bias of the diagnostic tile, the original JRC knots, or local losses.
It is a consistency gate, not a source-admission gate.

The prior exact PR head `10a6aa2137dec22183a9296c0aa88af2ec3fa6d0`
passed [CI 47692684649](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47692684649)
and [BLD4 47692684723](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47692684723).
No original-data artifact was downloaded in this work unit; direct
Linux raw-GitHub DNS resolution failed. No Neon write or model admission.
