<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->
# Offline NWS snowfall observation-role preflight

The bounded parser checks the exact input-byte SHA-256, table header, county-role
labels, inches, trace versus explicit zero, local clock and explicitly supplied
observation dates. A source event date does not imply that every observation was
made that day. No implicit UTC conversion, de-duplication into physical events,
geocoding, or asset/loss attribution occurs.

A deterministic regression uses only author-created synthetic text. An additional
local verification used four public NWS New York winter-event archive HTML
pages, accessible via [the storm archive](https://www.weather.gov/okx/stormarchive).
The four exact local source originals yielded 125, 56, 88 and 78 report roles
respectively, 10 trace roles overall, and 50 observations on the next local day
in the January 18 case. These are source-role counts, not independent events or
an exposure inventory. No external source bytes or individual measurement
rows are committed.

Run against a separately acquired permitted original:

```sh
python -m research_runners.nws_snowfall_report_preflight_v0 ORIGINAL.html \
  --sha256 EXACT_SHA256 --observation-day YYYY-MM-DD
```

Use one `--observation-day` per explicitly supported local calendar date. A
future format change, missing source date, unexpected row or hash must be
reviewed; it is not silently approximated. Scientific or rights admission,
spatial footprint, insured exposure and actual losses are outside this tool.
