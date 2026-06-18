"""Hardware boundary. Mock is the default and records every accepted command."""

from __future__ import annotations

from dataclasses import asdict
from typing import Protocol

from calibration_agent.models import RobotPose
from calibration_agent.robot.safety import SafetyLimits


class RobotAdapter(Protocol):
    def move_to(self, pose: RobotPose, speed: int) -> None: ...
    def open_gripper(self) -> None: ...
    def close_gripper(self) -> None: ...
    def dispose(self) -> None: ...


class MockRobotAdapter:
    def __init__(self, limits: SafetyLimits | None = None):
        self.limits = limits or SafetyLimits()
        self.commands: list[dict] = []
        self.disposed = False

    def move_to(self, pose: RobotPose, speed: int = 30) -> None:
        self.limits.validate_move(pose, speed)
        self.commands.append({"type": "move_to", "pose": asdict(pose), "speed": speed})

    def open_gripper(self) -> None:
        self.commands.append({"type": "open_gripper"})

    def close_gripper(self) -> None:
        self.commands.append({"type": "close_gripper"})

    def dispose(self) -> None:
        self.disposed = True
        self.commands.append({"type": "dispose"})

