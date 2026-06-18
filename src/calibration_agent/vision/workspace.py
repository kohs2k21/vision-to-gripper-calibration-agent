"""A4 ArUco workspace detection and pixel-to-paper homography."""

from __future__ import annotations

import cv2
import numpy as np

from calibration_agent.models import Point2D


class WorkspaceNotVisible(RuntimeError):
    pass


class A4Workspace:
    def __init__(self, marker_positions_cm: dict[int, tuple[float, float]]):
        self.marker_positions_cm = marker_positions_cm
        dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        self.detector = cv2.aruco.ArucoDetector(dictionary, cv2.aruco.DetectorParameters())
        self.homography: np.ndarray | None = None
        self.marker_centers_px: dict[int, Point2D] = {}

    def detect_marker_centers(self, frame: np.ndarray) -> dict[int, Point2D]:
        corners, ids, _ = self.detector.detectMarkers(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
        if ids is None:
            return {}
        return {
            int(marker_id): Point2D(*map(float, corners[index][0].mean(axis=0)))
            for index, marker_id in enumerate(ids.flatten())
        }

    def calibrate(self, frame: np.ndarray) -> None:
        centers = self.detect_marker_centers(frame)
        required = set(self.marker_positions_cm)
        if not required.issubset(centers):
            raise WorkspaceNotVisible(f"Missing workspace markers: {sorted(required - set(centers))}")
        marker_ids = sorted(required)
        source = np.array([[centers[i].x, centers[i].y] for i in marker_ids], np.float32)
        target = np.array([self.marker_positions_cm[i] for i in marker_ids], np.float32)
        homography, _ = cv2.findHomography(source, target)
        if homography is None:
            raise WorkspaceNotVisible("Could not calculate workspace homography")
        self.homography = homography
        self.marker_centers_px = centers

    def pixel_to_paper_cm(self, point_px: Point2D) -> Point2D:
        if self.homography is None:
            raise RuntimeError("Workspace must be calibrated first")
        source = np.array([[[point_px.x, point_px.y]]], np.float32)
        x, y = cv2.perspectiveTransform(source, self.homography)[0][0]
        return Point2D(round(float(x), 3), round(float(y), 3))

    def contains_pixel(self, point_px: Point2D) -> bool:
        required = (0, 1, 2, 3)
        if not all(i in self.marker_centers_px for i in required):
            return False
        polygon = np.array(
            [[self.marker_centers_px[i].x, self.marker_centers_px[i].y] for i in required],
            np.float32,
        )
        return cv2.pointPolygonTest(polygon, (point_px.x, point_px.y), False) >= 0

