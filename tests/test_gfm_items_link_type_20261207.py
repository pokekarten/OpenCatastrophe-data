# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for malformed GFM STAC items-link values."""
import unittest

from research_runners.gfm_stac_collection_contract_20261206 import valid_items_link


class TestItemsLink(unittest.TestCase):
    def test_items_link_rejects_non_string_values(self):
        for value in (42, True, None, [], {}, 0.5):
            with self.subTest(value=value):
                self.assertIs(valid_items_link(value), False)

    def test_items_link_accepts_only_canonical_url(self):
        self.assertTrue(valid_items_link("https://stac.eodc.eu/api/v1/collections/GFM/items"))
        self.assertFalse(valid_items_link("https://evil.example/api/v1/collections/GFM/items"))
        self.assertFalse(valid_items_link("https://stac.eodc.eu/api/v1/collections/GFM/items?limit=1"))


if __name__ == "__main__":
    unittest.main()
