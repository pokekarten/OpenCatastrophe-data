# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Pinned World Bank WDI GDP intake using the existing WDI validator."""
from research_runners.wdi_population_sample_v0 import _parse_wdi, WdiError as WdiGdpError

SOURCE_URL = "https://api.worldbank.org/v2/country/USA/indicator/NY.GDP.MKTP.CD?date=2022%3A2024&format=json&per_page=10"
SOURCE_SHA256 = "fe13e9f5309a02204ea38fb1c61e0cace2004674df45f610a0f323f19f471058"

def parse(raw: bytes) -> dict:
    return _parse_wdi(raw, source_sha256=SOURCE_SHA256, indicator="NY.GDP.MKTP.CD",
                      unit="current US dollars (indicator definition)",
                      scope="national annual GDP at current prices/current US$; not constant-price real GDP, geolocated exposure, insured value or loss")
