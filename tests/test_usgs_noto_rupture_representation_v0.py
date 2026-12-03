# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic geometry and product provenance checks."""
from decimal import Decimal
import unittest

from research_runners import usgs_noto_rupture_representation_v0 as noto


def shape():
    ring = [[136, 37, 1], [137, 37, 1], [137, 38, 17], [136, 38, 17], [136, 37, 1]]
    return {"type": "FeatureCollection",
            "metadata": {"id": noto.EVENT, "mag": Decimal("7.5"),
                         "time": noto.TIME + ".000000Z"},
            "features": [{"geometry": {"type": "MultiPolygon", "coordinates": [[ring]]}}]}


class NotoRuptureTests(unittest.TestCase):
    def test_horizontal_footprint_depends_on_lon_lat_not_depth(self):
        ring = noto.outline(shape())
        self.assertTrue(noto.ring_contains(Decimal("136.4"), Decimal("37.6"), ring))
        self.assertTrue(noto.ring_contains(136, Decimal("37.6"), ring))
        self.assertFalse(noto.ring_contains(Decimal("137.1"), Decimal("37.6"), ring))
        self.assertFalse(noto.ring_contains(37, 136, ring))

    def test_open_or_degenerate_polygon_rejected(self):
        d = shape()
        ring = d["features"][0]["geometry"]["coordinates"][0][0]
        ring[-1] = ring[1]
        with self.assertRaisesRegex(ValueError, "nonclosed"):
            noto.outline(d)

    def test_distinct_event_or_unknown_fsp_schema_rejected(self):
        bad = shape()
        bad["metadata"]["id"] = "different"
        with self.assertRaisesRegex(ValueError, "event identity"):
            noto.outline(bad)
        with self.assertRaisesRegex(ValueError, "schema/event"):
            noto.patches("not a finite-fault product")

    def test_pins_both_products_before_parsing(self):
        with self.assertRaisesRegex(ValueError, "pinned"):
            noto.replay(b"x" * noto.FSP_SIZE, b"x" * noto.RUPTURE_SIZE)
