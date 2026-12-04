# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Fictional ordered CHF event path, not a stochastic annual loss model."""
from fractions import Fraction
import json

from research_runners.swiss_crop_hail_synthetic_loss_bridge_v0 import integer, rational


def amount(value):
    if type(value) not in (int, Fraction) or not 0 <= value <= 10**12:
        raise ValueError("bounded exact loss in CHF centimes required")
    return Fraction(value)


def choose_outcome(report, index):
    """Select one explicitly numbered fictional outcome, never the mean."""
    if (report.get("schema_version") != "swiss-hail-synthetic-occurrence-xl-v0"
            or report.get("synthetic_only") is not True or report.get("currency") != "CHF"
            or report.get("unit") != "centime" or report.get("cat_model_admitted") is not False):
        raise ValueError("fictional CHF occurrence report required")
    rows = report["outcomes"]
    integer(index, "outcome index", len(rows) - 1)
    row = rows[index]
    return amount(Fraction(**row["insured_ct"]))


def tower_path(events, layers):
    """Apply disjoint original-IL layers in one fictional cover-year path.

    Premium convention: only consumed reinstated capacity, pro rata amount,
    no time adjustment; exact fractions, no settlement rounding. The event
    day is an ordinal within a fictional 366-day year, not a calendar date.
    """
    if not 1 <= len(events) <= 366 or not 1 <= len(layers) <= 8:
        raise ValueError("bounded nonempty fictional events and layers required")
    recovered = []
    last_end = 0
    for layer in layers:
        if set(layer) != {"attachment_ct", "limit_ct", "reinstatements", "base_premium_ct", "rate_bps"}:
            raise ValueError("exact fictional layer fields required")
        att = integer(layer["attachment_ct"], "attachment")
        limit = integer(layer["limit_ct"], "limit")
        integer(layer["reinstatements"], "reinstatements", 3)
        integer(layer["base_premium_ct"], "base premium")
        integer(layer["rate_bps"], "premium rate", 20000)
        if not limit or att < last_end:
            raise ValueError("positive nonoverlapping ordered layer bands required")
        last_end = att + limit
        recovered.append(Fraction(0))
    total_il = total_premium = Fraction(0)
    output = []
    last_day = 0
    for event in events:
        if set(event) != {"day", "realised_insured_ct"}:
            raise ValueError("explicit realised fictional event loss required")
        day = integer(event["day"], "event day", 366)
        if day <= last_day:
            raise ValueError("events must be strictly ordered within one cover year")
        last_day = day
        il = amount(event["realised_insured_ct"])
        event_ceded = event_premium = Fraction(0)
        details = []
        for i, layer in enumerate(layers):
            limit = layer["limit_ct"]
            cap = limit * (1 + layer["reinstatements"])
            before = recovered[i]
            ceded = min(max(il - layer["attachment_ct"], 0), limit, cap - before)
            recovered[i] += ceded
            used = max(recovered[i] - limit, 0) - max(before - limit, 0)
            premium = used * Fraction(layer["base_premium_ct"] * layer["rate_bps"], limit * 10000)
            event_ceded += ceded
            event_premium += premium
            details.append({"layer_index": i, "ceded_ct": rational(ceded),
                            "remaining_capacity_ct": rational(cap - recovered[i]),
                            "incremental_ri_premium_ct": rational(premium)})
        if not 0 <= event_ceded <= il:
            raise AssertionError("fictional event cession conservation")
        total_il += il
        total_premium += event_premium
        output.append({"day": day, "insured_ct": rational(il), "ceded_ct": rational(event_ceded),
                       "net_ct": rational(il - event_ceded), "layers": details})
    total_ceded = sum(recovered)
    return {"schema_version": "swiss-hail-synthetic-tower-path-v0", "currency": "CHF", "unit": "centime",
            "synthetic_only": True, "single_ordered_path_only": True, "annual_ep_authorized": False,
            "cat_model_admitted": False, "premium_convention": "consumed_reinstated_limit_no_time",
            "insured_ct": rational(total_il), "ceded_ct": rational(total_ceded),
            "net_ct": rational(total_il - total_ceded), "ri_premium_ct": rational(total_premium),
            "base_premium_ct": sum(layer["base_premium_ct"] for layer in layers), "events": output}


def demo():
    from research_runners.swiss_crop_hail_synthetic_occurrence_xl_v0 import demo as occurrence_demo
    report = occurrence_demo()
    return tower_path([{"day": day, "realised_insured_ct": choose_outcome(report, i)}
                       for day, i in ((1, 3), (2, 2), (3, 3))], [
        {"attachment_ct": 1000000, "limit_ct": 1500000, "reinstatements": 1,
         "base_premium_ct": 300000, "rate_bps": 10000},
        {"attachment_ct": 2500000, "limit_ct": 2000000, "reinstatements": 0,
         "base_premium_ct": 400000, "rate_bps": 0},
    ])


if __name__ == "__main__":
    print(json.dumps(demo(), sort_keys=True))
