"""
The radial part of OpenCV's lens distortion models.

The standard model has the coefficients k1, k2, p1, p2, k3. The extended
model, which OpenCV calls rational, divides by a second polynomial with
the coefficients k4, k5, k6. With those at zero both are identical.
"""

import math

import numpy as np

# Upper bound for the normalized undistorted radius searched for the
# limit of the distortion model.
_RADIAL_SEARCH_MAX = 4.0
_RADIAL_SEARCH_STEPS = 4000
# The extended model can also fold back far outside the usual range.
_EXTENDED_SEARCH_MAX = 1000.0
_EXTENDED_SEARCH_STEPS = 1000
# Keep away from the radius where the distortion model folds back.
_RADIAL_SAFETY = 0.98


def _radial_coefficients(distortion: np.ndarray) -> tuple[float, ...]:
    """The coefficients k1 to k6, with zeros for missing ones."""
    k1, k2, _p1, _p2, k3, k4, k5, k6 = (
        list(np.ravel(distortion)) + [0.0] * 8
    )[:8]
    return k1, k2, k3, k4, k5, k6


def is_extended(distortion: np.ndarray) -> bool:
    """Whether any coefficient beyond the standard model is in use."""
    return any(_radial_coefficients(distortion)[3:])


def radial_scale(distortion: np.ndarray, r2: np.ndarray) -> np.ndarray:
    """The radial distortion factor for squared undistorted radii."""
    k1, k2, k3, k4, k5, k6 = _radial_coefficients(distortion)
    scale = 1 + k1 * r2 + k2 * r2 * r2 + k3 * r2 * r2 * r2
    if is_extended(distortion):
        scale = scale / (1 + k4 * r2 + k5 * r2 * r2 + k6 * r2 * r2 * r2)
    return scale


def radial_limit(distortion: np.ndarray) -> float:
    """
    The largest normalized undistorted radius the radial distortion model
    maps one-to-one.

    Beyond this radius the distorted radius stops growing, so the model
    folds back and would mirror image content. The extended model also
    ends where its denominator reaches zero.
    """
    k1, k2, k3, k4, k5, k6 = _radial_coefficients(distortion)
    r = np.linspace(0.0, _RADIAL_SEARCH_MAX, _RADIAL_SEARCH_STEPS)
    if is_extended(distortion):
        far = np.geomspace(
            _RADIAL_SEARCH_MAX, _EXTENDED_SEARCH_MAX, _EXTENDED_SEARCH_STEPS
        )
        r = np.concatenate([r, far[1:]])
    r2 = r * r
    slope = 1 + 3 * k1 * r2 + 5 * k2 * r2**2 + 7 * k3 * r2**3
    folded = slope <= 0
    if is_extended(distortion):
        numerator = 1 + k1 * r2 + k2 * r2**2 + k3 * r2**3
        denominator = 1 + k4 * r2 + k5 * r2**2 + k6 * r2**3
        denominator_slope = 2 * k4 * r2 + 4 * k5 * r2**2 + 6 * k6 * r2**3
        folded = slope * denominator <= numerator * denominator_slope
        folded |= denominator <= 0
    indices = np.nonzero(folded)[0]
    if indices.size == 0:
        return math.inf
    return float(r[indices[0]]) * _RADIAL_SAFETY


def distorted_limit(distortion: np.ndarray) -> float:
    """The largest normalized distorted radius the model can produce."""
    limit = radial_limit(distortion)
    if not math.isfinite(limit):
        return math.inf
    return limit * float(radial_scale(distortion, np.array(limit**2)))


__all__ = [
    "distorted_limit",
    "is_extended",
    "radial_limit",
    "radial_scale",
]
