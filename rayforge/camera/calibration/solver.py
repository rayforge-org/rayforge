"""Fit a lens model to detected points and choose the best one."""

import logging
import math
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, cast

import cv2
import numpy as np

from ..distortion import distorted_limit

logger = logging.getLogger(__name__)

# The extended model has more freedom, so it needs enough frames to be
# fitted and checked reliably.
MIN_EXTENDED_FRAMES = 8
VALIDATION_FOLDS = 4
# The extended model replaces a usable standard model only if it is
# clearly better on unseen frames, and a standard model that does not
# cover the frame unless it is clearly worse.
CLEARLY_BETTER = 0.95
CLEARLY_WORSE = 1.05
# Smaller gains than this many pixels are noise.
MIN_GAIN = 0.01
# OpenCV returns more values than the extended model uses.
EXTENDED_COEFFICIENTS = 8

Size = tuple[int, int]


@dataclass(frozen=True)
class LensSolution:
    """A fitted lens model with the pose of the target in each frame."""

    rms: float
    camera_matrix: np.ndarray
    distortion: np.ndarray
    rvecs: list[np.ndarray]
    tvecs: list[np.ndarray]


@dataclass(frozen=True)
class CalibrationFrames:
    """The matching object and image points of all captured frames."""

    object_points: list[np.ndarray]
    image_points: list[np.ndarray]
    image_size: Size

    def __len__(self) -> int:
        return len(self.object_points)

    def subset(self, indices: list[int]) -> "CalibrationFrames":
        return CalibrationFrames(
            [self.object_points[i] for i in indices],
            [self.image_points[i] for i in indices],
            self.image_size,
        )


def solve(frames: CalibrationFrames, extended: bool = False) -> LensSolution:
    """Fit the standard or the extended lens model to all frames."""
    rms, camera_matrix, distortion, rvecs, tvecs = cv2.calibrateCamera(
        objectPoints=frames.object_points,
        imagePoints=frames.image_points,
        imageSize=frames.image_size,
        cameraMatrix=cast(Any, None),
        distCoeffs=cast(Any, None),
        flags=cv2.CALIB_RATIONAL_MODEL if extended else 0,
    )
    return LensSolution(
        rms=rms,
        camera_matrix=camera_matrix,
        distortion=distortion.flatten()[:EXTENDED_COEFFICIENTS],
        rvecs=list(rvecs),
        tvecs=list(tvecs),
    )


def solve_best(frames: CalibrationFrames) -> LensSolution:
    """
    Fit the lens model that suits the camera.

    The error of the fit itself always favors the extended model, so the
    models are compared on frames that were left out of the fit.
    """
    standard = solve(frames)
    if len(frames) < MIN_EXTENDED_FRAMES:
        return standard
    try:
        extended = solve(frames, extended=True)
        standard_error, extended_error = _held_out_errors(frames)
    except cv2.error as e:
        logger.warning("Extended lens model could not be fitted: %s", e)
        return standard

    if _covers_frame(standard, frames.image_size):
        accurate = (
            extended_error <= CLEARLY_BETTER * standard_error
            and standard_error - extended_error >= MIN_GAIN
        )
    else:
        accurate = extended_error <= CLEARLY_WORSE * standard_error
    use_extended = (
        accurate
        and _covers_points(extended, frames)
        and (
            _covers_frame(extended, frames.image_size)
            or _reach(extended) >= _reach(standard)
        )
    )
    logger.info(
        "Held-out error: standard %.4f, extended %.4f; using %s model",
        standard_error,
        extended_error,
        "extended" if use_extended else "standard",
    )
    return extended if use_extended else standard


def _held_out_errors(frames: CalibrationFrames) -> tuple[float, float]:
    """The error on unseen frames of the standard and extended model."""
    folds = range(VALIDATION_FOLDS)
    with ThreadPoolExecutor(max_workers=VALIDATION_FOLDS) as pool:
        errors = [
            list(
                pool.map(
                    lambda fold, extended=extended: _fold_errors(
                        frames, fold, extended
                    ),
                    folds,
                )
            )
            for extended in (False, True)
        ]
    standard, extended = (
        math.sqrt(float(np.concatenate(squares).mean())) for squares in errors
    )
    return standard, extended


def _fold_errors(
    frames: CalibrationFrames, fold: int, extended: bool
) -> np.ndarray:
    """Squared pixel errors of every fourth frame, fitted on the rest."""
    indices = range(len(frames))
    training = [i for i in indices if i % VALIDATION_FOLDS != fold]
    solution = solve(frames.subset(training), extended)
    errors = []
    for i in indices[fold::VALIDATION_FOLDS]:
        object_points = frames.object_points[i]
        image_points = frames.image_points[i]
        _found, rvec, tvec = cv2.solvePnP(
            object_points,
            image_points,
            solution.camera_matrix,
            solution.distortion,
        )
        projected, _ = cv2.projectPoints(
            object_points,
            rvec,
            tvec,
            solution.camera_matrix,
            solution.distortion,
        )
        offsets = projected.reshape(-1, 2) - image_points
        errors.append((offsets**2).sum(axis=1))
    return np.concatenate(errors)


def _reach(solution: LensSolution) -> float:
    """The largest pixel distance from the lens center the model covers."""
    focal_length = min(
        solution.camera_matrix[0, 0], solution.camera_matrix[1, 1]
    )
    return distorted_limit(solution.distortion) * float(focal_length)


def _covers(solution: LensSolution, points: np.ndarray) -> bool:
    center = solution.camera_matrix[:2, 2]
    distances = np.linalg.norm(points - center, axis=1)
    return bool(distances.max() < _reach(solution))


def _covers_frame(solution: LensSolution, image_size: Size) -> bool:
    width, height = image_size
    corners = np.array([[0, 0], [width, 0], [width, height], [0, height]])
    return _covers(solution, corners)


def _covers_points(solution: LensSolution, frames: CalibrationFrames) -> bool:
    return _covers(solution, np.concatenate(frames.image_points))


__all__ = ["CalibrationFrames", "LensSolution", "solve", "solve_best"]
