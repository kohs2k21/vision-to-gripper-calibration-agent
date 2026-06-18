"""Bounded deterministic XY calibration shared by C1 and C2."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot

from calibration_agent.models import Point2D


@dataclass(frozen=True)
class CalibrationPolicy:
    alpha: float = 0.5
    max_step_xy_cm: float = 0.5
    xy_threshold_cm: float = 1.0
    max_xy_iterations: int = 15


@dataclass(frozen=True)
class CalibrationStep:
    error_cm: Point2D
    correction_cm: Point2D
    error_norm_cm: float
    converged: bool


def _clamp(value: float, limit: float) -> float:
    return max(-limit, min(limit, value))


def calculate_xy_step(
    object_paper_cm: Point2D,
    gripper_marker_paper_cm: Point2D,
    policy: CalibrationPolicy,
) -> CalibrationStep:
    error = Point2D(
        object_paper_cm.x - gripper_marker_paper_cm.x,
        object_paper_cm.y - gripper_marker_paper_cm.y,
    )
    norm = hypot(error.x, error.y)
    correction = Point2D(
        _clamp(policy.alpha * error.x, policy.max_step_xy_cm),
        _clamp(policy.alpha * error.y, policy.max_step_xy_cm),
    )
    return CalibrationStep(error, correction, norm, norm <= policy.xy_threshold_cm)

