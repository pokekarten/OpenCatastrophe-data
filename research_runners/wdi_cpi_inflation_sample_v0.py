# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Pinned national annual CPI inflation intake. This is not a claim-cost model."""
from research_runners.wdi_population_sample_v0 import _parse_wdi, WdiError

SOURCE_URL = "https://api.worldbank.org/v2/country/JPN;IND;THA/indicator/FP.CPI.TOTL.ZG?date=2022:2025&format=json&per_page=100&source=2"
SOURCE_SHA256 = "8cd6d0d50f9dc6966aafe35c316c60cb32ab99cd2f2c791fc902b7b4494535b3"

def parse(raw: bytes) -> dict:
    return _parse_wdi(raw, source_sha256=SOURCE_SHA256, indicator="FP.CPI.TOTL.ZG",
                      unit="annual percentage change in consumer prices (indicator definition)",
                      scope="national annual CPI inflation; contextual price indicator, not CPI index level, claims/repair/insurance inflation, forecast, exposure, premium or loss",
                      countries=(("JPN", "JP"), ("IND", "IN"), ("THA", "TH")),
                      years=("2022", "2023", "2024", "2025"),
                      vintage="2026-12-16", value_kind="signed_decimal", native_decimal=1)
