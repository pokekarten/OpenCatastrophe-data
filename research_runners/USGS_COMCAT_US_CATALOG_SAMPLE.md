# USGS ComCat bounded catalog sample

One real, small USGS FDSN Event API response was fetched on 2026-12-25
10:24:19 UTC using the fixed query
`https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&limit=1&orderby=time&eventtype=earthquake&nodata=204&catalog=us`.
The 1,013-byte original is retained at
`fixtures/usgs_comcat/latest-us-catalog-event.json`, SHA-256
`1631ac5959c92f022a80bb307a1fcabec1fbf7fd357a99caf01ce45ef4672c11`.

The exact response contains one reviewed catalog record, `us7000u8fw`, with
origin time 2026-12-25 09:24:35.530 UTC, reported `ml` magnitude 2.5 and
origin coordinates longitude -153.531°, latitude 60.1664°, depth 162.684 km.
GeoJSON's coordinate order is longitude/latitude/depth; USGS ComCat depth is
kilometres. These are an earthquake origin and a local-magnitude report, not
a ShakeMap, ground-motion sample, wave effect, frequency estimate or loss.
The query `catalog=us` selects one record from the USGS catalog; response
metadata also lists contributing source codes, so the event's upstream network
context must remain visible in later use.

USGS copyright guidance says USGS-produced data are generally in the U.S.
public domain, while third-party materials can carry separate restrictions:
<https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits>.
This is a bounded USGS catalog response, not a blanket clearance for other
contributing records, linked products, photographs or third-party material.
Credit: “Source: U.S. Geological Survey, ANSS Comprehensive Earthquake
Catalog (ComCat), queried 2026-12-25.”

The sample uses the existing offline ComCat original-response gate and adds
an exact frozen catalog query plus response-URL binding. The receipt remains
`OFFLINE_ORIGINAL_BODY_SHAPE_ONLY_NOT_ADMITTED`; rights and model admission
remain false. `received_at_utc_asserted` records the local retrieval time, not
an independently trusted timestamp.

Run: `python -m unittest tests/test_usgs_comcat_original_response_gate_v0.py tests/test_usgs_comcat_us_catalog_sample_v0.py -v`.
