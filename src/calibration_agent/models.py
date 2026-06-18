"""Typed data exchanged by vision, calibration, robot, and evaluation modules."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class Point2D:
    x: float
    y: float


@dataclass(frozen=True)
class RobotPose:
    x: float
    y: float
    z: float


class Condition(str, Enum):
    RAW = "C0"
    DETERMINISTIC = "C1"
    AGENT_ASSISTED = "C2"


class RecoveryAction(str, Enum):
    RETRY_OBSERVATION = "RETRY_OBSERVATION"
    REQUEST_USER_RESET = "REQUEST_USER_RESET"
    REDUCE_XY_STEP = "REDUCE_XY_STEP"
    INCREASE_APPROACH_Z = "INCREASE_APPROACH_Z"
    CONTINUE_XY_CALIBRATION = "CONTINUE_XY_CALIBRATION"
    START_Z_SEARCH = "START_Z_SEARCH"
    ABORT_SESSION = "ABORT_SESSION"


@dataclass(frozen=True)
class Observation:
    object_paper_cm: Point2D
    gripper_marker_paper_cm: Point2D | None
    workspace_marker_ids: tuple[int, ...]
    captured_at: str
    confidence: float

    def to_dict(self) -> dict:
        return asdict(self)

