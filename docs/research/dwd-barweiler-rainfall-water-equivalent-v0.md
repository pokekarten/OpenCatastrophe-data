<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# DWD Barweiler rainfall water-equivalent conversion

This change extends the existing station consumer in
[`dwd_barweiler_bernd_precipitation_v0.py`](../../research_runners/dwd_barweiler_bernd_precipitation_v0.py).
It converts a published precipitation depth in millimeters to equivalent
liters per square meter: 1 mm × 1 m² = 1 liter. The result keeps the station's
point support; it is not a catchment volume, runoff estimate, or flood depth.

The actual official DWD historical station archives were fetched and passed
through the consumer in this run. Their byte counts and SHA-256 values matched
the existing pins:

- Ten-minute archive: 925,176 bytes,
  `49bcb792bc36768f31add80ec9bcbd402faddac072198b847bef80abe47b8331`.
- Hourly archive: 836,942 bytes,
  `da510cf476f5a047a5ff6251448ad59283aa0412a28010924448cdef5a7a0a62`.

DWD CDC publishes the observations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The source links, product documentation, station-period scope and upstream
attribution are recorded in
[`dwd-barweiler-bernd-precipitation-v0.md`](dwd-barweiler-bernd-precipitation-v0.md).
No external source bytes are redistributed in this change.

The actual run returned 97 numeric ten-minute observations summing to
87.66 mm, one explicit `-999` missing label, and 46 absent labels. Its new
equivalent-depth output is 87.66 L/m² over the same observed intervals, not a
complete-day amount. The hourly series returned 16 numeric observations
summing to 80.0 mm and 8 absent labels; its equivalent is 80.0 L/m². Missing
and absent intervals remain null and are not treated as zero. The existing
hourly-to-ten-minute aggregation and its cadence sensitivity remain unchanged.

The focused test checks the 1:1 physical conversion, preserves explicit
missingness, and rejects negative or missing sentinel values as conversion
inputs. Run it with:

```sh
python -m unittest tests/test_dwd_barweiler_bernd_precipitation_v0.py -v
```
