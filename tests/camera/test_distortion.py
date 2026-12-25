import math

import cv2
import numpy as np
import pytest

from rayforge.camera.correction import (
    content_preserving_camera_matrix,
    undistort_maps,
)
from rayforge.camera.distortion import (
    distorted_limit,
    is_extended,
    radial_limit,
    radial_scale,
)
from rayforge.camera.outside_view import LensModel, world_to_raw

_SIZE = (1440, 1080)
_MATRIX = np.array([[875.0, 0.0, 720.0], [0.0, 875.0, 504.0], [0.0, 0.0, 1.0]])
_STANDARD = np.array([-0.98, 1.75, 0.008, -0.002, -1.75])
_EXTENDED = np.array(
    [-0.867, 0.198, 0.006, -0.002, 1.028, -0.261, -0.841, 1.974]
)


def test_zero_coefficients_give_the_standard_model():
    padded = np.concatenate([_STANDARD, np.zeros(3)])

    assert not is_extended(padded)
    assert radial_limit(padded) == radial_limit(_STANDARD)
    matrix = content_preserving_camera_matrix(_MATRIX, _STANDARD, _SIZE)
    np.testing.assert_array_equal(
        content_preserving_camera_matrix(_MATRIX, padded, _SIZE), matrix
    )
    for expected, actual in zip(
        undistort_maps(_MATRIX, _STANDARD, matrix, _SIZE),
        undistort_maps(_MATRIX, padded, matrix, _SIZE),
    ):
        np.testing.assert_array_equal(expected, actual)


def test_extended_model_matches_opencv():
    points = np.array([[0.0, 0.0], [0.4, -0.3], [-0.9, 0.7], [1.2, 1.0]])
    lens = LensModel(_MATRIX, _EXTENDED, np.eye(3))

    x, y, valid = world_to_raw(np.eye(3), lens, points[:, 0], points[:, 1])

    expected, _ = cv2.projectPoints(
        np.column_stack([points, np.ones(len(points))]),
        np.zeros(3),
        np.zeros(3),
        _MATRIX,
        _EXTENDED,
    )
    assert valid.all()
    np.testing.assert_allclose(
        np.column_stack([x, y]), expected.reshape(-1, 2), atol=1e-6
    )


def test_limit_of_an_extended_model_that_folds():
    # r / (1 + r^2) grows up to r = 1 and shrinks beyond.
    distortion = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0])

    assert radial_limit(distortion) == pytest.approx(0.98, abs=0.01)
    assert distorted_limit(distortion) == pytest.approx(0.5, abs=0.01)


def test_limit_of_an_extended_model_that_folds_far_out():
    # r / (1 + 0.01 r^2) grows up to r = 10.
    distortion = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.01, 0.0, 0.0])

    assert radial_limit(distortion) == pytest.approx(9.8, abs=0.1)


def test_limit_stops_where_the_denominator_reaches_zero():
    # r / (1 - 0.25 r^2) has a pole at r = 2.
    distortion = np.array([0.0, 0.0, 0.0, 0.0, 0.0, -0.25, 0.0, 0.0])

    assert radial_limit(distortion) == pytest.approx(1.96, abs=0.01)


def test_limit_is_infinite_without_a_fold():
    assert radial_limit(np.zeros(5)) == math.inf
    assert radial_limit(_EXTENDED) == math.inf
    assert distorted_limit(_EXTENDED) == math.inf


def test_extended_correction_keeps_the_frame_border():
    output = content_preserving_camera_matrix(_MATRIX, _EXTENDED, _SIZE)
    assert output[0, 0] == pytest.approx(output[1, 1])

    maps = undistort_maps(_MATRIX, _EXTENDED, output, _SIZE)

    raw_x, raw_y = cv2.convertMaps(maps[0], maps[1], cv2.CV_32FC1)
    width, height = _SIZE
    assert raw_x[504, 0] < 15 and raw_x[504, -1] > width - 15
    assert raw_y[0, 720] < 15 and raw_y[-1, 720] > height - 15


def test_extended_correction_is_not_shrunk_by_extreme_angles():
    # Reaches about 89 degrees at the frame corners.
    distortion = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 1.45, 0.0, 0.0])
    distortion[0] = 0.02
    matrix = _MATRIX.copy()
    matrix[0, 0] = matrix[1, 1] = 1400.0

    output = content_preserving_camera_matrix(matrix, distortion, _SIZE)

    assert output[0, 0] >= 0.99 * (_SIZE[0] - 1) / (2 * 2.0)


def test_radial_scale_divides_by_the_second_polynomial():
    distortion = np.array([0.1, 0.0, 0.0, 0.0, 0.0, 0.3, 0.0, 0.0])

    assert radial_scale(distortion, np.array(2.0)) == pytest.approx(1.2 / 1.6)
