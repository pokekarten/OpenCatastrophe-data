# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Fictional CHF crop-hail scenario; no original data or annual loss calibration.

A Bernoulli damage indicator with a fixed conditional damage fraction is an
explicit toy assumption, not a vulnerability fitted to the Swiss study.
"""
from fractions import Fraction
import json


def integer(value, label, maximum=10**12):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError(f"invalid {label}")
    return value


def rational(value):
    return {"numerator": value.numerator, "denominator": value.denominator}


def scenario(positions, hail_mm, curves):
    """Expected physical and insured loss, with per-location occurrence terms.

    CHF centimes are exact rational expectations, not realised loss samples.
    Curves are step functions (inclusive lower bound, no linear interpolation).
    """
    if not positions or len(positions) > 10000:
        raise ValueError("bounded nonempty fictional positions required")
    if not curves:
        raise ValueError("explicit fictional vulnerability required")
    for points in curves.values():
        previous = -1
        previous_p = previous_d = 0
        for intensity, p, d in points:
            integer(intensity, "intensity mm", 160)
            integer(p, "damage probability basis points", 10000)
            integer(d, "conditional damage basis points", 10000)
            if intensity <= previous or p < previous_p or d < previous_d:
                raise ValueError("curve not strictly ordered and monotone")
            previous, previous_p, previous_d = intensity, p, d
        if not points or points[0] != (0, 0, 0):
            raise ValueError("curve must start at zero hazard and damage")
    total_value = 0
    ground_up = insured = Fraction(0)
    seen = set()
    for row in positions:
        if set(row) != {"id", "cell", "crop", "value_ct", "deductible_ct", "limit_ct"}:
            raise ValueError("unexpected fictional position fields")
        ident = row["id"]
        if not isinstance(ident, str) or not ident.startswith("SYNTH-") or ident in seen:
            raise ValueError("unique synthetic position ID required")
        seen.add(ident)
        value = integer(row["value_ct"], "value")
        deductible = integer(row["deductible_ct"], "deductible")
        limit = integer(row["limit_ct"], "limit")
        if not value or row["cell"] not in hail_mm or row["crop"] not in curves:
            raise ValueError("missing value, hazard coverage or vulnerability")
        intensity = integer(hail_mm[row["cell"]], "MESHS mm", 160)
        _, p, d = next(knot for knot in reversed(curves[row["crop"]]) if knot[0] <= intensity)
        probability = Fraction(p, 10000)
        conditional_loss = value * Fraction(d, 10000)
        ground_up += probability * conditional_loss
        insured += probability * min(max(conditional_loss - deductible, 0), limit)
        total_value += value
    if not 0 <= insured <= ground_up <= total_value:
        raise AssertionError("fictional expected loss conservation")
    return {"currency": "CHF", "unit": "centime", "position_count": len(positions),
            "total_synthetic_value_ct": total_value,
            "expected_ground_up_ct": rational(ground_up),
            "expected_insured_ct": rational(insured),
            "synthetic_only": True, "realised_loss_samples": False,
            "conditional_severity_is_assumed_fixed": True,
            "vulnerability_calibrated": False, "annual_frequency_validated": False,
            "annual_ep_authorized": False, "cat_model_admitted": False}


def demo():
    # Authored fixture only; neither original coordinates nor insurer values.
    return scenario([
        {"id": "SYNTH-1", "cell": "A", "crop": "wheat", "value_ct": 10000000,
         "deductible_ct": 500000, "limit_ct": 2000000},
        {"id": "SYNTH-2", "cell": "B", "crop": "grapevine", "value_ct": 20000000,
         "deductible_ct": 1000000, "limit_ct": 3000000},
    ], {"A": 30, "B": 40}, {
        "wheat": [(0, 0, 0), (30, 5000, 2000)],
        "grapevine": [(0, 0, 0), (40, 2500, 4000)],
    })


if __name__ == "__main__":
    print(json.dumps(demo(), sort_keys=True))
