import hashlib
from pathlib import Path
import unittest

from research_runners import usgs_comcat_us_catalog_sample_v0 as sample
from research_runners import usgs_comcat_original_response_gate_v0 as gate

FIXTURE = Path("fixtures/usgs_comcat/latest-us-catalog-event.json")


class ComCatUSCatalogSampleTests(unittest.TestCase):
    def setUp(self):
        self.raw = FIXTURE.read_bytes()

    def test_actual_pinned_response_through_existing_gate(self):
        self.assertEqual(len(self.raw), 1013)
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), sample.SOURCE_SHA256)
        result = sample.parse(self.raw)
        self.assertEqual(result["event_id"], "us7000u8fw")
        self.assertEqual(result["origin_time_utc"], "2026-12-25T09:24:35.530000Z")
        self.assertEqual(result["magnitude"], 2.5)
        self.assertEqual(result["magnitude_type"], "ml")
        self.assertEqual(result["origin"], {"longitude_deg": -153.531, "latitude_deg": 60.1664,
                                             "depth_km": 162.684,
                                             "coordinate_order": "longitude, latitude, depth",
                                             "horizontal_crs": "WGS84"})
        self.assertEqual(result["receipt_classification"], "OFFLINE_ORIGINAL_BODY_SHAPE_ONLY_NOT_ADMITTED")
        self.assertFalse(result["rights_approved"])
        self.assertFalse(result["source_model_admitted"])

    def test_changed_bytes_and_wrong_query_rejected(self):
        with self.assertRaisesRegex(sample.ComCatSampleError, "SHA-256"):
            sample.parse(self.raw + b" ")
        with self.assertRaisesRegex(gate.ComCatOriginalBlocked, "query URL"):
            gate.verify_original_response(
                self.raw,
                exact_query=gate.EXACT_QUERY,
                received_at_utc=sample.RECEIVED_AT_UTC,
                media_type="application/json",
            )


if __name__ == "__main__":
    unittest.main()
