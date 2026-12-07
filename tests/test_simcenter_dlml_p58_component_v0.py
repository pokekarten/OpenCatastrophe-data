# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import math
import unittest

from research_runners import simcenter_dlml_p58_component_v0 as r


def fixture():
    row = {"Incomplete": "0", "Demand-Type": r.DEMAND, "Demand-Unit": "unitless",
           "Demand-Offset": "0", "Demand-Directional": "1"}
    for i, median in enumerate((.05, .09, .12), 1):
        row.update({f"LS{i}-Family": "lognormal", f"LS{i}-Theta_0": str(median),
                    f"LS{i}-Theta_1": "0.5", f"LS{i}-DamageStateWeights": "0.75|0.25" if i == 1 else ""})
    for s in ("Family", "Theta_0", "Theta_1", "DamageStateWeights"):
        row[f"LS4-{s}"] = ""
    meta = {"Description": "Bolted shear tab gravity connections",
            "LimitStates": {ls: dict.fromkeys(ds, {}) for ls, ds in r.MAPPING.items()}}
    return row, meta


class ComponentTests(unittest.TestCase):
    def test_exact_input_identity_before_csv_or_json(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            r.pinned_parameters(b"unreviewed", b"unreviewed")

    def test_order_and_exclusive_mass_across_demands(self):
        p = r.parameters(*fixture())
        self.assertEqual(r.probabilities(p, 0)["exclusive_damage_state_probabilities"]["DS0"], 1.)
        for drift in (1e-300, .001, .05, .12, .5, 1.):
            with self.subTest(drift=drift):
                result = r.probabilities(p, drift)
                q = list(result["limit_state_exceedance"].values())
                ds = result["exclusive_damage_state_probabilities"]
                self.assertGreaterEqual(q[0], q[1])
                self.assertGreaterEqual(q[1], q[2])
                self.assertAlmostEqual(math.fsum(ds.values()), 1)
                self.assertTrue(all(0 <= v <= 1 for v in ds.values()))
                self.assertAlmostEqual(ds["DS1"], 3 * ds["DS2"])
                self.assertAlmostEqual(ds["DS1"] + ds["DS2"], q[0] - q[1])
        self.assertEqual(r.probabilities(p, .05)["limit_state_exceedance"]["LS1"], .5)

    def test_wrong_semantics_and_non_nested_curves_rejected(self):
        for changed in ({"Demand-Unit": "g"}, {"Demand-Directional": "0"}, {"LS2-Theta_1": "0.6"},
                        {"LS3-Theta_0": ".07"}, {"LS1-DamageStateWeights": "0.75|0.3"},
                        {"LS4-Family": "lognormal"}, {"LS1-Theta_0": "NaN"}):
            row, meta = fixture()
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                r.parameters({**row, **changed}, meta)
        row, meta = fixture()
        del meta["LimitStates"]["LS1"]["DS2"]
        with self.assertRaisesRegex(ValueError, "mapping"):
            r.parameters(row, meta)

    def test_invalid_input_not_interpreted_as_drift(self):
        p = r.parameters(*fixture())
        for drift in (-1, float("inf"), float("nan"), 4, True, False, None, "0.04", [], {}):
            with self.subTest(drift=drift), self.assertRaises(ValueError):
                r.probabilities(p, drift)
