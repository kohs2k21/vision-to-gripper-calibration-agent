import numpy as np

from calibration_agent.models import Point2D
from calibration_agent.vision.workspace import A4Workspace


def test_pixel_to_paper_uses_explicit_homography():
    workspace = A4Workspace({0: (2, 2), 1: (27.7, 2), 2: (27.7, 19), 3: (2, 19)})
    workspace.homography = np.eye(3)
    assert workspace.pixel_to_paper_cm(Point2D(3.25, 4.5)) == Point2D(3.25, 4.5)
