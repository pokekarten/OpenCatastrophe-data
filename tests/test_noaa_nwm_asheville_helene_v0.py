# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import base64
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from research_runners import noaa_nwm_asheville_helene_v0 as nwm

try:
    from netCDF4 import Dataset
except ImportError:
    Dataset = None


class ExactHourTests(unittest.TestCase):
    def test_identity_blocks_before_opening_netcdf(self):
        for raw, pin in ((b"wrong", nwm.T21), (b"\x00" * nwm.T22.size, nwm.T22)):
            with self.assertRaisesRegex(ValueError, "identity"):
                nwm.model_payload(raw, pin)

    def test_reject_fill_out_of_range_or_unknown_scale(self):
        args = {"fill": nwm.FILL, "valid_range": (0, 5_000_000), "scale": nwm.SCALE, "offset": 0}
        self.assertEqual(nwm.number_from_packed(2000, **args), 2000 * nwm.SCALE)
        for raw, update in ((nwm.FILL, {}), (-1, {}), (5_000_001, {}), (1, {"scale": .1}),
                            (1, {"offset": 1}), (1, {"fill": -1})):
            with self.subTest(raw=raw, update=update), self.assertRaises(ValueError):
                nwm.number_from_packed(raw, **{**args, **update})

    def test_pairs_only_matching_hours_and_denominator(self):
        t21, t22 = (nwm.fixed_hour(h).isoformat() for h in (21, 22))
        off_grid = nwm.usgs.PEAK_TIME.isoformat()
        obs = {t21: 100., t22: 200., off_grid: 300.}
        rows = nwm.paired_diagnostics([(t22, 250.), (t21, 110.)], obs)
        self.assertEqual([x["relative_error_pct"] for x in rows], [10., 25.])
        for series, gauge in (([(t21, 100.), (off_grid, 200.)], obs), ([(t21, 100.), (t21, 200.)], obs),
                              ([(t21, 100.), (t22, 200.)], {t21: 100., t22: 0.}),
                              ([(t21, 100.), (t22, float("nan"))], obs),
                              ([(t21, 1e308), (t22, 200.)], {t21: 1e-300, t22: 200.}),
                              ([(t21, 1e308), (t22, 200.)], {t21: 1., t22: 200.})):
            with self.assertRaises(ValueError):
                nwm.paired_diagnostics(series, gauge)


@unittest.skipIf(Dataset is None, "optional netCDF4 binding not installed")
class SyntheticNetCDFTests(unittest.TestCase):
    def make(self, reach_ids=(nwm.REACH, 200), nudge=0, minutes=28_791_180, streamflow=3000, reference_minutes=28_791_000, flow_units="m3 s-1"):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "fixture.nc"
            with Dataset(path, "w") as nc:
                nc.setncatts({"NWM_version_number": "v3.0", "code_version": "v5.3.0-alpha1",
                              "Conventions": "CF-1.6", "model_output_type": "channel_rt",
                              "model_configuration": "analysis_and_assimilation", "station_dimension": "feature_id",
                              "model_output_valid_time": "2024-09-27_21:00:00",
                              "model_initialization_time": "2024-09-27_18:00:00"})
                for key, value in (("time", minutes), ("reference_time", reference_minutes)):
                    nc.createDimension(key, 1)
                    v = nc.createVariable(key, "i4", (key,))
                    v.units = nwm.TIME_UNITS
                    v[:] = [value]
                nc.createDimension("feature_id", 2)
                v = nc.createVariable("feature_id", "i8", ("feature_id",))
                v.comment = "NHDPlusv2 ComIDs within CONUS"
                v[:] = reach_ids
                for name, value, low in (("streamflow", streamflow, 0), ("nudge", nudge, -5_000_000)):
                    v = nc.createVariable(name, "i4", ("feature_id",), fill_value=nwm.FILL)
                    v.setncatts({"units": flow_units if name == "streamflow" else "m3 s-1", "valid_range": [low, 5_000_000],
                                "scale_factor": nwm.SCALE, "add_offset": 0., "missing_value": nwm.FILL})
                    v.set_auto_maskandscale(False)
                    v[:] = [value, 1]
            return path.read_bytes()

    def parse(self, **kw):
        raw = self.make(**kw)
        pin = nwm.Pin(len(raw), hashlib.sha256(raw).hexdigest(),
                      base64.b64encode(hashlib.md5(raw, usedforsecurity=False).digest()).decode(), 21, 18)
        with patch.object(nwm, "FEATURE_COUNT", 2):
            return nwm.model_payload(raw, pin)

    def test_raw_pack_decoded_once_and_exact_schema_rejections(self):
        t, value = self.parse()
        self.assertEqual(t, nwm.fixed_hour(21).isoformat())
        self.assertAlmostEqual(value, 30., places=5)
        for kw, error in (({"nudge": 10}, "nonzero"), ({"minutes": 28_791_179}, "UTC hour"),
                          ({"reach_ids": (nwm.REACH, nwm.REACH)}, "exactly one"),
                          ({"reach_ids": (100, 200)}, "exactly one"),
                          ({"streamflow": nwm.FILL}, "missing/out-of-range"),
                          ({"streamflow": -1}, "missing/out-of-range"),
                          ({"nudge": nwm.FILL}, "missing/out-of-range"),
                          ({"reference_minutes": 28_790_999}, "UTC hour"),
                          ({"flow_units": "ft3 s-1"}, "schema changed")):
            with self.subTest(kw=kw), self.assertRaisesRegex(ValueError, error):
                self.parse(**kw)
