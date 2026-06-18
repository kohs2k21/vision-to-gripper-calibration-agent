"""Deterministic robot command validation."""

from __future__ import annotations

from dataclasses import dataclass

from calibration_agent.models import RobotPose


class SafetyViolation(ValueError):
    pass


@dataclass(frozen=True)
class SafetyLimits:
    x_range_cm: tuple[float, float] = (-20.0, 20.0)
    y_range_cm: tuple[float, float] = (-10.0, 20.0)
    z_range_cm: tuple[float, float] = (0.0, 28.25)
    speed_range: tuple[int, int] = (1, 50)

    def validate_move(self, pose: RobotPose, speed: int) -> None:
        checks = (
            ("x", pose.x, self.x_range_cm),
            ("y", pose.y, self.y_range_cm),
            ("z", pose.z, self.z_range_cm),
            ("speed", speed, self.speed_range),
        )
        for name, value, allowed in checks:
            if not allowed[0] <= value <= allowed[1]:
                raise SafetyViolation(f"{name}={value} outside {allowed}")

