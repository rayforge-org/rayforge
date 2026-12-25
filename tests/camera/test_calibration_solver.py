from unittest.mock import patch

import cv2
import numpy as np
import pytest

from rayforge.camera.calibration import solver
from rayforge.camera.calibration.solver import CalibrationFrames, solve_best
from rayforge.camera.distortion import is_extended

_SIZE = (1440, 1080)
_GRID = np.array(
    [[x * 20.0, y * 20.0, 0.0] for y in range(6) for x in range(5)],
    dtype=np.float32,
)


def _project_equidistant(points: np.ndarray, focal_length: float):
    """A true wide-angle lens: radius proportional to the angle."""
    distance = np.hypot(points[:, 0], points[:, 1])
    angle = np.arctan2(distance, points[:, 2])
    scale = focal_length * angle / np.maximum(distance, 1e-9)
    return points[:, :2] * scale[:, None]


def _project_plain(points: np.ndarray, focal_length: float):
    return points[:, :2] / points[:, 2:] * focal_length


def _frames(project, focal_length, count, max_angle) -> CalibrationFrames:
    """Noisy views of a tilted card spread over the frame."""
    rng = np.random.default_rng(1)
    object_points, image_points = [], []
    width, height = _SIZE
    while len(object_points) < count:
        rotation, _ = cv2.Rodrigues(rng.normal(0, 0.25, 3))
        angle = np.radians(rng.uniform(0, max_angle))
        direction = rng.uniform(0, 2 * np.pi)
        center = rng.uniform(250, 380) * np.array(
            [
                np.tan(angle) * np.cos(direction),
                np.tan(angle) * np.sin(direction),
                1.0,
            ]
        )
        points = (_GRID - _GRID.mean(axis=0)) @ rotation.T + center
        pixels = project(points, focal_length) + [width / 2, height / 2]
        inside = np.all((pixels > 2) & (pixels < [width - 2, height - 2]), 1)
        if inside.sum() < 12:
            continue
        pixels = pixels + rng.normal(0, 0.2, pixels.shape)
        object_points.append(_GRID[inside])
        image_points.append(pixels[inside].astype(np.float32))
    return CalibrationFrames(object_points, image_points, _SIZE)


def test_wide_angle_lens_uses_the_extended_model():
    frames = _frames(_project_equidistant, 800.0, 24, 60)

    solution = solve_best(frames)

    assert is_extended(solution.distortion)
    assert solution.distortion.shape == (8,)
    assert solver._covers_frame(solution, _SIZE)
    assert solution.rms < solver.solve(frames).rms
    assert len(solution.rvecs) == len(frames)


def test_normal_lens_keeps_the_standard_model():
    frames = _frames(_project_plain, 1400.0, 16, 25)

    solution = solve_best(frames)

    assert not is_extended(solution.distortion)
    np.testing.assert_array_equal(
        solution.distortion, solver.solve(frames).distortion
    )


def test_few_frames_keep_the_standard_model():
    frames = _frames(
        _project_equidistant, 800.0, solver.MIN_EXTENDED_FRAMES - 1, 60
    )

    assert not is_extended(solve_best(frames).distortion)


@pytest.mark.parametrize(
    "errors, extended", [((0.5, 0.51), True), ((0.5, 0.6), False)]
)
def test_extended_model_must_hold_up_on_unseen_frames(errors, extended):
    frames = _frames(_project_equidistant, 800.0, 24, 60)

    with (
        patch.object(solver, "_held_out_errors", return_value=errors),
        patch.object(solver, "_covers_frame", side_effect=[False, True]),
    ):
        solution = solve_best(frames)

    assert is_extended(solution.distortion) == extended


def test_failure_of_the_extended_model_is_not_fatal():
    frames = _frames(_project_equidistant, 800.0, 10, 50)

    with patch.object(
        solver, "_held_out_errors", side_effect=cv2.error("no convergence")
    ):
        solution = solve_best(frames)

    assert not is_extended(solution.distortion)
