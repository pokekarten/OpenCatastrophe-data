# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Replay the exact DEU CountryStats CSV distribution, not the footprint CSV."""

import argparse
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

BASE = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/"
        "GHS_OBAT_GLOBE_R2024A/GHS_OBAT_COUNTRYSTATS_GLOBE_R2024A")
CSV = "GHS_OBAT_STATS_DEU_E2020_R2024A_V1_0.csv"
GUIDE = "GHS-OBAT_R2024_online_v2.pdf"
SOURCE = f"{BASE}/V1-0/{CSV.removesuffix('.csv')}.zip"
ARCHIVE_BYTES = 1_746_127
ARCHIVE_SHA256 = "4a12bfa054ee60a18005b5d6a03342d946bafc89768d0f58519794b16ddfa95c"
MEMBERS = {
    CSV: (6995, "d2ac4c44512ebc37e7d4d1d46089b8131a8c91dff7a151fcb511585b59625252"),
    GUIDE: (1820332, "101e9e9b9efe6668d811559eef9de07b21ffb3d5a86b29cab16561bbdb8391a6"),
}
ADM1 = frozenset({
    "TOTAL", "XXX", "Baden-Württemberg", "Bayern", "Berlin", "Brandenburg",
    "Bremen", "Hamburg", "Hessen", "Mecklenburg-Vorpommern", "Niedersachsen",
    "Nordrhein-Westfalen", "Rheinland-Pfalz", "Saarland", "Sachsen",
    "Sachsen-Anhalt", "Schleswig-Holstein", "Thüringen",
})
RANGE = ("min", "q1", "median", "average", "q3", "max")
SURFACE = tuple(f"Surface_{s}_sqm" for s in RANGE)
HEIGHT = tuple(f"Height_{s}" for s in RANGE)
SHAPE = tuple(f"Shapefactor_{s}" for s in RANGE)
USE = tuple(f"Footprint_count_Use_{i}" for i in range(3))
EPOCH = tuple(f"Footprint_count_Epoch_{i}" for i in range(6))
USE_AREA = tuple(f"Footprint_surface_ha_Use_{i}" for i in range(3))
EPOCH_AREA = tuple(f"Footprint_surface_ha_Epoch_{i}" for i in range(6))
HEADER = ("country", "adm1", *SURFACE, "Surface_sum_ha", *HEIGHT, *SHAPE,
          *USE, *USE_AREA, *EPOCH, *EPOCH_AREA)
TOLERANCE_HA = Decimal("0.00001")
DECIMAL = re.compile(r"[0-9]+(?:\.[0-9]+)?")
INTEGER = re.compile(r"[0-9]+")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def validate_csv(raw):
    """Validate nationally additive counts and areas, not quantile additivity."""
    if type(raw) is not bytes or len(raw) > 16384:
        raise ValueError("CSV byte bound")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if tuple(reader.fieldnames or ()) != HEADER:
        raise ValueError("unexpected CSV schema")
    rows = {}
    area_delta = Decimal(0)
    for row in reader:
        key = row["adm1"]
        if row["country"] != "DEU" or key not in ADM1 or key in rows or None in row:
            raise ValueError("invalid or duplicate country/ADM1 row")
        fields = {}
        for name in HEADER[2:]:
            text = row[name]
            is_count = name in USE or name in EPOCH
            if (not isinstance(text, str) or len(text) > 32
                    or not (INTEGER if is_count else DECIMAL).fullmatch(text)):
                raise ValueError(f"{key}: invalid unsigned numeric field {name}")
            fields[name] = Decimal(text)
        for group in (SURFACE, HEIGHT, SHAPE):
            minimum, q1, median, average, q3, maximum = (fields[k] for k in group)
            if not (minimum <= q1 <= median <= q3 <= maximum
                    and minimum <= average <= maximum):
                raise ValueError(f"{key}: invalid sample statistic order")
        if sum(fields[k] for k in USE) != sum(fields[k] for k in EPOCH):
            raise ValueError(f"{key}: inconsistent usage/epoch footprint counts")
        for group in (USE_AREA, EPOCH_AREA):
            delta = abs(sum(fields[k] for k in group) - fields["Surface_sum_ha"])
            area_delta = max(area_delta, delta)
            if delta > TOLERANCE_HA:
                raise ValueError(f"{key}: inconsistent usage/epoch footprint area")
        rows[key] = fields
    if set(rows) != ADM1:
        raise ValueError("expected TOTAL, 16 named ADM1 rows and publisher bucket XXX")
    total = rows["TOTAL"]
    breakdown = [r for key, r in rows.items() if key != "TOTAL"]
    if any(sum(r[k] for r in breakdown) != total[k] for k in (*USE, *EPOCH)):
        raise ValueError("ADM1 count totals do not reconcile")
    national_area_delta = sum(r["Surface_sum_ha"] for r in breakdown) - total["Surface_sum_ha"]
    if abs(national_area_delta) > TOLERANCE_HA:
        raise ValueError("ADM1 area totals do not reconcile")
    return {
        "row_count": len(rows),
        "column_count": len(HEADER),
        "named_adm1_count": len(rows) - 2,
        "xxx_retained_as_published": True,
        "total_footprints": int(sum(total[k] for k in USE)),
        "total_footprint_area_ha": str(total["Surface_sum_ha"]),
        "xxx_footprints": int(sum(rows["XXX"][k] for k in USE)),
        "exact_national_count_lanes": len(USE) + len(EPOCH),
        "national_area_delta_ha": str(national_area_delta),
        "max_class_area_delta_ha": str(area_delta),
    }


def inspect_archive(raw):
    """Accept only the byte-pinned provider archive and its two known members."""
    if type(raw) is not bytes or len(raw) != ARCHIVE_BYTES or sha256(raw) != ARCHIVE_SHA256:
        raise ValueError("DEU CountryStats original archive identity mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        if (len(entries) != len(MEMBERS) or {i.filename for i in entries} != set(MEMBERS)
                or any(i.file_size != MEMBERS[i.filename][0] for i in entries)):
            raise ValueError("unexpected provider archive members")
        if z.testzip() is not None:
            raise ValueError("provider archive CRC mismatch")
        if any(sha256(z.read(name)) != expected for name, (_, expected) in MEMBERS.items()):
            raise ValueError("provider member identity mismatch")
        report = validate_csv(z.read(CSV))
    return {
        "source_url": SOURCE,
        "distribution": "COUNTRYSTATS_DEU_CSV_NOT_FOOTPRINT_LEVEL_CSV",
        "original_archive_bytes": ARCHIVE_BYTES,
        "original_archive_sha256": ARCHIVE_SHA256,
        "license_evidence_url": f"{BASE}/copyright.txt",
        "attribution": "European Commission Joint Research Centre / Florio et al. (2024); CC BY 4.0",
        "source_members": {name: {"bytes": n, "sha256": sha} for name, (n, sha) in MEMBERS.items()},
        "qa": report,
        "research_only": True,
        "model_input_approved": False,
        "limits": ["Footprints are not a cadastral count, insured portfolio, or insured value.",
                   "Use class 0 is outside the functional-use raster; XXX is retained as published.",
                   "Area and count reconciliation is not independent exposure validation."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    args = parser.parse_args()
    try:
        with args.archive.open("rb") as f:
            report = inspect_archive(f.read(ARCHIVE_BYTES + 1))
    except (OSError, ValueError, UnicodeError, csv.Error, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(report, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
