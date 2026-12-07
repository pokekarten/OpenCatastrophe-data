# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for malformed GFM STAC items-link values."""
from research_runners.gfm_stac_collection_contract_20261206 import valid_items_link


def test_items_link_rejects_non_string_values():
    for value in (42, True, None, [], {}, 0.5):
        assert valid_items_link(value) is False


def test_items_link_accepts_only_canonical_url():
    assert valid_items_link("https://stac.eodc.eu/api/v1/collections/GFM/items")
    assert not valid_items_link("https://evil.example/api/v1/collections/GFM/items")
    assert not valid_items_link("https://stac.eodc.eu/api/v1/collections/GFM/items?limit=1")
