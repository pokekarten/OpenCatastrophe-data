# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Research-only conservative depth uncertainty bounds for the pinned JRC curve.

No extrapolation, no monetary loss, no occupancy or model admission.
"""
import math
from research_runners.jrc_huizinga_europe_residential_v0 import checked_knots, interpolate


def bounded_fraction(knots, depth_m, uncertainty_m):
    """Return lower/upper reference fractions for a symmetric depth interval.

    Assumes monotone curve and an externally justified, nonnegative depth error.
    Both interval endpoints must remain inside the reviewed [0,6] m domain.
    """
    knots = checked_knots(knots)
    if any(type(x) not in (int, float) or not math.isfinite(x)
           for x in (depth_m, uncertainty_m)) or uncertainty_m < 0:
        raise ValueError("depth and uncertainty must be finite metres, uncertainty >= 0")
    lower, upper = depth_m - uncertainty_m, depth_m + uncertainty_m
    if lower < knots[0][0] or upper > knots[-1][0]:
        raise ValueError("depth uncertainty interval exceeds reviewed domain")
    return (interpolate(knots, lower), interpolate(knots, upper))
