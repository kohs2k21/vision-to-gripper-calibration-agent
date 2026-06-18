from calibration_agent.calibration.controller import CalibrationPolicy, calculate_xy_step
from calibration_agent.models import Point2D


def test_xy_step_is_bounded():
    step = calculate_xy_step(Point2D(10, 10), Point2D(0, 0), CalibrationPolicy())
    assert step.correction_cm == Point2D(0.5, 0.5)
    assert not step.converged


def test_xy_step_converges_inside_threshold():
    step = calculate_xy_step(Point2D(1, 1), Point2D(1.2, 1.2), CalibrationPolicy())
    assert step.converged

