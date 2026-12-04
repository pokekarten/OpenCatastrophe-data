# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Exact fictional conditional-event loss distribution; no annual EP or source data."""
from collections import defaultdict
from fractions import Fraction
import json

from research_runners.swiss_crop_hail_synthetic_loss_bridge_v0 import integer, rational, scenario


def occurrence_xl(positions, hail_mm, curves, *, attachment_ct, limit_ct):
    """Enumerate conditionally independent Bernoulli losses, then apply one XL.

    At most 12 positions, hence at most 4096 joint outcomes. Fractional CHF
    centimes are retained for the mathematical fixture; no payment rounding,
    annual capacity, reinstatements, premiums or empirical dependence model.
    """
    if not 1 <= len(positions) <= 12:
        raise ValueError("one to twelve fictional positions required")
    attachment = integer(attachment_ct, "XL attachment")
    limit = integer(limit_ct, "XL limit")
    baseline = scenario(positions, hail_mm, curves)
    states = {(Fraction(0), Fraction(0)): Fraction(1)}
    for row in positions:
        _, p, d = next(knot for knot in reversed(curves[row["crop"]])
                       if knot[0] <= hail_mm[row["cell"]])
        probability = Fraction(p, 10000)
        gul = row["value_ct"] * Fraction(d, 10000)
        il = min(max(gul - row["deductible_ct"], 0), row["limit_ct"])
        new = defaultdict(Fraction)
        for (g, i), mass in states.items():
            if probability < 1:
                new[g, i] += mass * (1 - probability)
            if probability > 0:
                new[g + gul, i + il] += mass * probability
        states = new
    if sum(states.values()) != 1:
        raise AssertionError("joint probability mass does not conserve")
    expected = dict.fromkeys(("ground_up", "insured", "ceded", "net"), Fraction(0))
    outcomes = []
    for (gul, il), mass in sorted(states.items()):
        ceded = min(max(il - attachment, 0), limit)
        net = il - ceded
        if not 0 <= net <= il <= gul <= baseline["total_synthetic_value_ct"]:
            raise AssertionError("fictional outcome loss conservation")
        amounts = {"ground_up": gul, "insured": il, "ceded": ceded, "net": net}
        for name, value in amounts.items():
            expected[name] += mass * value
        outcomes.append({"probability": rational(mass),
                         **{name + "_ct": rational(value) for name, value in amounts.items()}})
    if (rational(expected["ground_up"]) != baseline["expected_ground_up_ct"]
            or rational(expected["insured"]) != baseline["expected_insured_ct"]
            or expected["insured"] != expected["ceded"] + expected["net"]):
        raise AssertionError("fictional expectation does not conserve")
    return {"schema_version": "swiss-hail-synthetic-occurrence-xl-v0",
            "currency": "CHF", "unit": "centime", "synthetic_only": True,
            "conditional_independence_assumed": True, "outcomes_are_not_annual_samples": True,
            "occurrence_attachment_ct": attachment, "occurrence_limit_ct": limit,
            "outcomes": outcomes, "expected": {name + "_ct": rational(value)
                                               for name, value in expected.items()},
            "vulnerability_calibrated": False, "annual_frequency_validated": False,
            "annual_ep_authorized": False, "cat_model_admitted": False}


def demo():
    return occurrence_xl([
        {"id": "SYNTH-1", "cell": "A", "crop": "wheat", "value_ct": 10000000,
         "deductible_ct": 500000, "limit_ct": 2000000},
        {"id": "SYNTH-2", "cell": "B", "crop": "grapevine", "value_ct": 20000000,
         "deductible_ct": 1000000, "limit_ct": 3000000},
    ], {"A": 30, "B": 40}, {
        "wheat": [(0, 0, 0), (30, 5000, 2000)],
        "grapevine": [(0, 0, 0), (40, 2500, 4000)],
    }, attachment_ct=2000000, limit_ct=1500000)


if __name__ == "__main__":
    print(json.dumps(demo(), sort_keys=True))
