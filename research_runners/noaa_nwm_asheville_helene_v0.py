# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Paired offline replay of NOAA NWM object and USGS Asheville discharge."""
import argparse
import base64
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

from research_runners import usgs_asheville_helene_discharge_v0 as usgs

REACH = 22162094
FEATURE_COUNT = 2_776_734
TIME_UNITS = "minutes since 1970-01-01 00:00:00 UTC"
SCALE = 0.009999999776482582
FILL = -999900


@dataclass(frozen=True)
class Pin:
    size: int
    sha: str
    md5_b64: str
    valid_hour: int
    reference_hour: int


T21 = Pin(8398996, "279542e9bea7b553c0e74efc01844515fd0414fd2663a85102e00018ebb3b15f",
          "PiZxlqKeFKTy9dJrpimeHQ==", 21, 18)
T22 = Pin(8395924, "8607d0bebd8b777f3b5cf68785f6ff092fdbd0dfd65e5e619a824cadffcea82e",
          "lIXlgZ5LLmQ7+AtcpbZ8dA==", 22, 19)


def fixed_hour(hour):
    return datetime(2024, 9, 27, hour, tzinfo=timezone.utc)


def number_from_packed(raw, *, fill, valid_range, scale, offset):
    if (fill != FILL or scale != SCALE or offset != 0
            or raw == fill or not valid_range[0] <= raw <= valid_range[1]):
        raise ValueError("unreviewed CF packing or missing/out-of-range NOAA value")
    return raw * scale + offset


def model_payload(raw, pin):
    if (len(raw) != pin.size or hashlib.sha256(raw).hexdigest() != pin.sha
            or base64.b64encode(hashlib.md5(raw, usedforsecurity=False).digest()).decode() != pin.md5_b64):
        raise ValueError("NOAA object length or identity mismatch")
    from netCDF4 import Dataset
    import numpy as np

    valid, reference = fixed_hour(pin.valid_hour), fixed_hour(pin.reference_hour)
    with Dataset("pinned-source.nc", memory=raw) as nc:
        headers = {"NWM_version_number": "v3.0", "code_version": "v5.3.0-alpha1",
                   "Conventions": "CF-1.6", "model_output_type": "channel_rt",
                   "model_configuration": "analysis_and_assimilation", "station_dimension": "feature_id",
                   "model_output_valid_time": valid.strftime("%Y-%m-%d_%H:%M:%S"),
                   "model_initialization_time": reference.strftime("%Y-%m-%d_%H:%M:%S")}
        if any(nc.getncattr(key) != value for key, value in headers.items()):
            raise ValueError("unreviewed NOAA output metadata")
        nc.set_auto_maskandscale(False)
        for key, t in (("time", valid), ("reference_time", reference)):
            v = nc[key]
            if (v.shape != (1,) or v.dimensions != (key,) or v.units != TIME_UNITS
                    or v.dtype.kind != "i" or int(v[0]) != int(t.timestamp()) // 60):
                raise ValueError("NOAA numeric time and exact required UTC hour differ")
        aid = nc["feature_id"]
        if (aid.shape != (FEATURE_COUNT,) or aid.dimensions != ("feature_id",)
                or aid.dtype.kind != "i" or "NHDPlusv2 ComIDs within CONUS" not in aid.comment):
            raise ValueError("NOAA source reach identifier axis is not the reviewed CONUS COMID axis")
        unique_hit = np.flatnonzero(aid[:] == REACH)
        if unique_hit.size != 1:
            raise ValueError("exactly one verified NOAA reach required")
        idx = int(unique_hit[0])

        def decode(name, ranges):
            v = nc[name]
            if (v.units != "m3 s-1" or v.dtype.kind != "i" or v.shape != (FEATURE_COUNT,)
                    or v.dimensions != ("feature_id",) or tuple(v.valid_range) != ranges
                    or int(v.missing_value) != FILL):
                raise ValueError("NOAA source discharge/nudge schema changed")
            return number_from_packed(int(v[idx]), fill=int(v._FillValue), valid_range=ranges,
                                      scale=float(v.scale_factor), offset=float(v.add_offset))

        streamflow = decode("streamflow", (0, 5_000_000))
        if decode("nudge", (-5_000_000, 5_000_000)) != 0:
            raise ValueError("nonzero streamflow nudge at target reach in pinned NOAA output")
    return valid.isoformat(), streamflow


def paired_diagnostics(model_values, observed_grid):
    times = tuple(fixed_hour(i).isoformat() for i in (21, 22))
    if len(model_values) != len(times) or set(t for t, _ in model_values) != set(times):
        raise ValueError("exact model valid-time pair required; no interpolation")
    rows = []
    for t, simulated in sorted(model_values):
        observed = observed_grid.get(t)
        if (observed is None or not math.isfinite(observed) or observed <= 0
                or not math.isfinite(simulated) or simulated < 0):
            raise ValueError("missing or invalid same-hour observation or model discharge")
        error = simulated - observed
        relative_error = 100 * (error / observed)
        if not math.isfinite(error) or not math.isfinite(relative_error):
            raise ValueError("nonfinite same-hour discharge diagnostic")
        rows.append({"valid_utc": t, "simulated_m3_s": simulated, "observed_m3_s": observed,
                     "model_minus_observed_m3_s": error, "relative_error_pct": relative_error})
    return rows


def replay(continuous, annual, t21, t22):
    observations = usgs.benchmark(continuous, annual, include_series=True)
    modeled = (model_payload(t21, T21), model_payload(t22, T22))
    return {"gauge": usgs.SITE, "noaa_nwm_comid": REACH, "nwm_version": "v3.0",
            "source_variant": "analysis_and_assimilation",
            "object_path_variant": "analysis_assim_no_da",
            "target_reach_nudge_zero_only": True,
            "assimilation_independence_established": False,
            "model_object_sha256": [T21.sha, T22.sha],
            "usgs_original_response_sha256": observations["original_response_sha256"],
            "usgs_canonical_values_sha256": observations["canonical_values_sha256"],
            "matched_exact_hour_observations": paired_diagnostics(modeled, dict(observations["regular_series"])),
            "off_grid_annual_peak_context_only": observations["off_grid_annual_peak"],
            "independent_validation_established": False, "model_input_admitted": False}


def bounded(path, cap):
    with path.open("rb") as stream:
        return stream.read(cap + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("continuous", "annual-peak", "t21", "t22"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    a = parser.parse_args()
    try:
        result = replay(bounded(a.continuous, usgs.CONTINUOUS_CAP), bounded(a.annual_peak, usgs.PEAK_CAP),
                        bounded(a.t21, T21.size), bounded(a.t22, T22.size))
    except (OSError, ValueError, ImportError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
