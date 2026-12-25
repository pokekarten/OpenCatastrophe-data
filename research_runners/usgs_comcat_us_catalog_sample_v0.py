"""Source-bound interpretation of one small USGS ComCat catalog response."""
from datetime import datetime, timezone
from hashlib import sha256
import json

from research_runners import usgs_comcat_original_response_gate_v0 as gate

SOURCE_QUERY = gate.US_CATALOG_QUERY
SOURCE_SHA256 = "1631ac5959c92f022a80bb307a1fcabec1fbf7fd357a99caf01ce45ef4672c11"
RECEIVED_AT_UTC = "2026-12-25T10:24:19Z"
SOURCE_EVENT_ID = "us7000u8fw"


class ComCatSampleError(ValueError):
    pass


def parse(raw: bytes) -> dict:
    if type(raw) is not bytes or not raw:
        raise ComCatSampleError("original source bytes missing")
    digest = sha256(raw).hexdigest()
    if digest != SOURCE_SHA256:
        raise ComCatSampleError("pinned ComCat source SHA-256 mismatch")
    try:
        receipt = gate.verify_original_response(
            raw,
            exact_query=SOURCE_QUERY,
            received_at_utc=RECEIVED_AT_UTC,
            media_type="application/json",
        )
        document = json.loads(raw.decode("utf-8"))
    except (gate.ComCatOriginalBlocked, UnicodeError, json.JSONDecodeError) as exc:
        raise ComCatSampleError("original ComCat response rejected") from exc
    if document.get("metadata", {}).get("url") != SOURCE_QUERY:
        raise ComCatSampleError("response is not bound to the exact pinned query")
    feature = document["features"][0]
    properties = feature["properties"]
    if (feature.get("id") != SOURCE_EVENT_ID or properties.get("net") != "us"
            or properties.get("type") != "earthquake" or properties.get("status") != "reviewed"):
        raise ComCatSampleError("pinned event identity or review status mismatch")
    magnitude = properties.get("mag")
    magnitude_type = properties.get("magType")
    event_time = properties.get("time")
    coordinates = feature["geometry"]["coordinates"]
    if (type(magnitude) not in (int, float) or magnitude_type != "ml"
            or type(event_time) is not int or len(coordinates) != 3):
        raise ComCatSampleError("unsupported event magnitude, time or origin geometry")
    longitude, latitude, depth_km = coordinates
    return {
        "source_id": "usgs.anss.comcat",
        "source_sha256": digest,
        "source_bytes": len(raw),
        "query": SOURCE_QUERY,
        "received_at_utc_asserted": RECEIVED_AT_UTC,
        "event_id": feature["id"],
        "catalog_network": properties["net"],
        "event_type": properties["type"],
        "status": properties["status"],
        "origin_time_utc": datetime.fromtimestamp(event_time / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z"),
        "magnitude": magnitude,
        "magnitude_type": magnitude_type,
        "origin": {"longitude_deg": longitude, "latitude_deg": latitude, "depth_km": depth_km,
                    "coordinate_order": "longitude, latitude, depth", "horizontal_crs": "WGS84"},
        "receipt_classification": receipt["classification"],
        "rights_approved": receipt["rights_approved"],
        "source_model_admitted": receipt["source_model_admitted"],
        "scope": "one USGS catalog earthquake origin record; not a shaking measurement, event footprint, frequency estimate or loss",
    }
