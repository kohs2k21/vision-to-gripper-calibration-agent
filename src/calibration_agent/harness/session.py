"""Session-scoped event logging and mock calibration execution."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from calibration_agent.calibration.controller import CalibrationPolicy, calculate_xy_step
from calibration_agent.models import Condition, Point2D, utc_now


class SessionLogger:
    def __init__(self, root: Path, condition: Condition):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_id = f"{stamp}_{condition.value}_{uuid4().hex[:8]}"
        self.path = root / self.session_id
        self.path.mkdir(parents=True, exist_ok=False)
        self.events_path = self.path / "events.jsonl"
        self.write("session_started", {"condition": condition.value})

    def write(self, event_type: str, payload: dict) -> None:
        event = {"timestamp": utc_now(), "type": event_type, "payload": payload}
        with self.events_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")


def run_mock_session(root: Path) -> Path:
    logger = SessionLogger(root, Condition.DETERMINISTIC)
    policy = CalibrationPolicy()
    step = calculate_xy_step(Point2D(10.0, 10.0), Point2D(8.8, 10.4), policy)
    logger.write("calibration_step", asdict(step))
    logger.write("session_finished", {"converged": step.converged})
    return logger.path

