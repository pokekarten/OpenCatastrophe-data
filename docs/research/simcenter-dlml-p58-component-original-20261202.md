<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# NHERI DLML v3.2 FEMA P-58 component fragility reference

This qualifies one existing candidate, not an inventory or loss model.
The [SimCenter v3.2 release](https://github.com/NHERI-SimCenter/DamageAndLossModelLibrary/releases/tag/v3.2)
resolves to commit `869423b9ad21a8bfe5c40eee8db9eee13e4f61b9`.
Two small immutable originals in
[`seismic/building/component/FEMA P-58 2nd Edition`](https://github.com/NHERI-SimCenter/DamageAndLossModelLibrary/tree/869423b9ad21a8bfe5c40eee8db9eee13e4f61b9/src/dlml/data/seismic/building/component/FEMA%20P-58%202nd%20Edition)
returned HTTP 200 without redirects on 2 December 2026:

| Original | Bytes | SHA-256 |
| --- | ---: | --- |
| `fragility.csv` | 80,663 | `10ff7de0c090ed3b214a94a6c19064a05d2858b5c0acd89f5cd640fd9613389a` |
| `fragility.json` | 1,167,111 | `56bad6749c719af866b98bef26ffa8ec66efd4a6f2304bb19368dbb5de713bbe` |

The [pinned repository BSD-3-Clause license](https://github.com/NHERI-SimCenter/DamageAndLossModelLibrary/blob/869423b9ad21a8bfe5c40eee8db9eee13e4f61b9/LICENSE)
applies to the library as distributed. Its own metadata traces this
collection to the FEMA P-58 Volume 3 workbook (v3.1.2) with SimCenter
corrections and transformed damage-state representations. See
[FEMA implementation](https://www.fema.gov/sites/default/files/documents/fema_p-58-2-se_volume2_implementation.pdf)
and the [SimCenter changelog](https://github.com/NHERI-SimCenter/DamageAndLossModelLibrary/blob/869423b9ad21a8bfe5c40eee8db9eee13e4f61b9/data_sources/FEMA_P58/changelog.txt).
This is attributed inspection of the exact distributed derivative.
The upstream workbook was not acquired or independently reconciled; do
not infer blanket rights for all contributed data or republish source
files. No provider data files were added to Git.

## Exact offline reference

All 764 CSV IDs match the JSON component-key set, excluding its general
metadata key. Only the complete component `B.10.31.001`, a bolted shear
tab gravity connection, is evaluated. Its demand is **directional peak
interstory drift ratio**, unitless, not percent, PGA, spectral
acceleration, or ground displacement. The CSV and JSON agree on three
limit-state groups. LS1 branches to mutually exclusive DS1 and DS2; LS2
and LS3 correspond to DS3 and DS4. The three ordered lognormal medians
have common dispersion. The [SimCenter distribution documentation](https://nheri-simcenter.github.io/pelicun/api_reference/_autosummary/pelicun.uq.html)
defines lognormal parameters as median and log standard deviation.

Under the explicitly nested/perfectly correlated threshold assumption
used by the conventional
[exceedance approach](https://nheri-simcenter.github.io/pelicun/user_guide/pelicun_framework.html#damage-model),
subtract successive exceedance probabilities to obtain mutually
exclusive group probabilities. Apply the source conditional DS1/DS2
weights to LS1-only probability, never to the full LS1 exceedance
probability. At a hypothetical drift ratio of 0.04 (4%) the replay
returned LS1 exceedance 50.00%; the exclusive component states DS0/DS1/
DS2/DS3/DS4 were 50.00%, 43.55%, 2.29%, 3.58%, and 0.57%, respectively
(rounding). This is a deterministic check of a **component fragility**
reference, not the percentage of a building destroyed, empirical
building calibration, repair costs, coverage or an insured loss model.

Use the commit-pinned raw endpoints below, caps 100,000 and 1,300,000
bytes respectively, no redirects and no API keys. The evaluator itself
is network-free and rejects changed original bytes.

```sh
base='https://raw.githubusercontent.com/NHERI-SimCenter/DamageAndLossModelLibrary/869423b9ad21a8bfe5c40eee8db9eee13e4f61b9/src/dlml/data/seismic/building/component/FEMA%20P-58%202nd%20Edition'
curl -fsS --max-time 15 --max-filesize 100000 "$base/fragility.csv" -o /private/fragility.csv
curl -fsS --max-time 15 --max-filesize 1300000 "$base/fragility.json" -o /private/fragility.json
python -m research_runners.simcenter_dlml_p58_component_v0 \\
  --fragility-csv /private/fragility.csv --metadata-json /private/fragility.json --drift-ratio 0.04
```
