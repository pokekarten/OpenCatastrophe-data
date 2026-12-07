# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Research-only conservative depth uncertainty bounds for the pinned JRC curve.

No extrapolation, no monetary loss, no occupancy or model admission.
"""
from research_runners.jrc_huizinga_europe_residential_v0 import checked_knots, interpolate


def bounded_fraction(knots, depth_m, uncertainty_m):
    """Return lower/upper reference fractions for a symmetric depth interval.

    Assumes monotone curve and an externally justified, nonnegative depth error.
    Both interval endpoints must remain inside the reviewed [0,6] m domain.
    """
    knots = checked_knots(knots)
    if any(type(x) not in (int, float) for x in (depth_m, uncertainty_m)):
        raise ValueError("depth and uncertainty must be numeric metres")
    domain_low, domain_high = knots[0][0], knots[-1][0]
    if not domain_low <= depth_m <= domain_high:
        raise ValueError("depth exceeds reviewed domain")
    # Compare before arithmetic: huge integers must not overflow during float
    # conversion, and tiny positive errors at the upper endpoint must not
    # disappear when rounded in depth_m + uncertainty_m.
    if not 0 <= uncertainty_m <= min(depth_m - domain_low, domain_high - depth_m):
        raise ValueError("depth uncertainty interval exceeds reviewed domain")
    lower, upper = depth_m - uncertainty_m, depth_m + uncertainty_m
    if uncertainty_m > 0 and (lower == depth_m or upper == depth_m):
        raise ValueError("positive depth uncertainty is below numeric resolution")
    return (interpolate(knots, lower), interpolate(knots, upper))
