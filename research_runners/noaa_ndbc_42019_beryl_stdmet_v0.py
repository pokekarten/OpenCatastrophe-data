# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Offline qualification of one pinned NOAA/NDBC Beryl buoy archive."""
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import argparse
import json
import math
from pathlib import Path

URL = "https://dods.ndbc.noaa.gov/thredds/fileServer/data/stdmet/42019/42019h2024.nc"
SIZE = 2_955_116
SHA = "0ee8e54e1d31cb83f317206d98f6bdc271786bd9e831216a562010d4091203ab"
START = int(datetime(2024, 7, 7, 18, tzinfo=timezone.utc).timestamp())
END = int(datetime(2024, 7, 9, tzinfo=timezone.utc).timestamp())
FIELDS = {
    "wind_spd": (b"meters/second", 99),
    "gust": (b"meters/second", 99),
    "air_pressure": (b"hPa", 9999),
    "wave_height": (b"meters", 99),
}


def stamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def summarize(records):
    """Assess one fixed window; retain archive fills as missing, never zero."""
    if [t for t, _ in records] != list(range(START, END + 1, 600)):
        raise ValueError("unexpected UTC time coverage, order or cadence")
    summary = {}
    for key, (units, fill) in FIELDS.items():
        valid = [(t, float(values[key])) for t, values in records if values[key] != fill]
        if not valid or any(not math.isfinite(v) or v < 0 for _, v in valid):
            raise ValueError(f"invalid or empty {key}")
        fn = min if key == "air_pressure" else max
        extreme = fn(v for _, v in valid)
        summary[key] = {
            "unit": units.decode(), "valid": len(valid), "archive_fill": len(records) - len(valid),
            "extreme": round(extreme, 2), "extreme_timestamps_utc": [
                stamp(t) for t, v in valid if v == extreme
            ],
            "extreme_kind": fn.__name__,
        }
    return summary


def inspect(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(SIZE + 1)
    if len(raw) != SIZE or sha256(raw).hexdigest() != SHA:
        raise ValueError("not the pinned 42019h2024 NetCDF")
    from scipy.io import netcdf_file

    with netcdf_file(BytesIO(raw), "r", mmap=False) as ds:
        if ds.station != b"42019" or ds.conventions != b"COARDS":
            raise ValueError("unexpected station or NetCDF conventions")
        time, lat, lon = (ds.variables[k] for k in ("time", "latitude", "longitude"))
        if (time.dimensions != ("time",) or time.shape != (52698,)
                or time.units != b"seconds since 1970-01-01 00:00:00 UTC"
                or lat.dimensions != ("latitude",) or lon.dimensions != ("longitude",)
                or lat.shape != (1,) or lon.shape != (1,)
                or (lat.units, lon.units) != (b"degrees_north", b"degrees_east")
                or (round(float(lat.data[0]), 3), round(float(lon.data[0]), 3)) != (27.910, -95.345)):
            raise ValueError("unexpected station coordinates or time axis")
        for field, (units, fill) in FIELDS.items():
            value = ds.variables[field]
            if (value.dimensions != ("time", "latitude", "longitude")
                    or value.shape != (52698, 1, 1)
                    or value.units != units or value._FillValue != fill):
                raise ValueError(f"unexpected NetCDF field contract: {field}")
        records = [
            (int(t), {key: ds.variables[key].data[i, 0, 0] for key in FIELDS})
            for i, t in enumerate(time.data) if START <= t <= END
        ]
        archive_qc = ds.quality.decode()
    return {
        "source_url": URL, "bytes": SIZE, "sha256": SHA, "station": "42019",
        "lat_lon": [27.910, -95.345], "first_utc": stamp(START), "last_utc": stamp(END),
        "rows": len(records), "fields": summarize(records), "archive_qc": archive_qc,
        "anemometer_height_m_as_documented_in_nhc_table_3": 3.2,
        "use": "one offshore station event reference; not model admission",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_nc", type=Path)
    print(json.dumps(inspect(parser.parse_args().original_nc), indent=2, allow_nan=False))
