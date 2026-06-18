import pytest

from calibration_agent.models import RobotPose
from calibration_agent.robot.adapter import MockRobotAdapter
from calibration_agent.robot.safety import SafetyViolation


def test_mock_robot_records_safe_move():
    robot = MockRobotAdapter()
    robot.move_to(RobotPose(0, 10, 8), speed=30)
    assert robot.commands[0]["type"] == "move_to"


def test_mock_robot_rejects_out_of_range_move():
    robot = MockRobotAdapter()
    with pytest.raises(SafetyViolation):
        robot.move_to(RobotPose(30, 10, 8), speed=30)

