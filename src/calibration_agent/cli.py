"""Command-line entry point for the calibration harness."""

from __future__ import annotations

import argparse
from pathlib import Path

from calibration_agent.harness.session import run_mock_session


def main() -> int:
    parser = argparse.ArgumentParser(description="Vision-to-gripper calibration harness")
    parser.add_argument("command", choices=("mock-session",))
    parser.add_argument("--output", type=Path, default=Path("data/sessions"))
    args = parser.parse_args()
    if args.command == "mock-session":
        print(run_mock_session(args.output).resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

