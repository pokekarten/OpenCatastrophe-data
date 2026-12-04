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
