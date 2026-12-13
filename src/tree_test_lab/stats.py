"""Statistics."""

from __future__ import annotations

import math
from statistics import NormalDist

TOLERANCE = 1e-9


def ratio(num: int, den: int) -> float | None:
    """Return num/den, or None when den is zero."""
    return None if den == 0 else num / den


def wilson(k: int, n: int, confidence: float = 0.95) -> tuple[float, float] | None:
    """Wilson score interval for k successes in n trials.

    Args:
        k: Number of successes.
        n: Number of trials.
        confidence: Confidence level in (0, 1).

    Returns:
        (lower, upper) clipped to [0, 1], or None when n is zero.
    """
    if n == 0:
        return None
    z = NormalDist().inv_cdf(1 - (1 - confidence) / 2)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    low = 0.0 if k == 0 else max(0.0, centre - half)
    high = 1.0 if k == n else min(1.0, centre + half)
    return low, high
