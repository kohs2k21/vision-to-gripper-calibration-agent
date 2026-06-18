"""Configurable HSV detector for the four cylinder colors."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from calibration_agent.models import Point2D

HSV_RANGES = {
    "red": (((0, 80, 60), (10, 255, 255)), ((170, 80, 60), (180, 255, 255))),
    "green": (((38, 35, 40), (85, 255, 180)),),
    "blue": (((90, 70, 50), (130, 255, 255)),),
    "yellow": (((20, 80, 70), (35, 255, 255)),),
}


@dataclass(frozen=True)
class CylinderDetection:
    color: str
    center_px: Point2D
    area_px: float
    confidence: float


class CylinderDetector:
    def __init__(self, min_area_px: float = 300.0):
        self.min_area_px = min_area_px

    def detect(self, frame: np.ndarray) -> list[CylinderDetection]:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        kernel = np.ones((5, 5), np.uint8)
        detections: list[CylinderDetection] = []
        for color, ranges in HSV_RANGES.items():
            mask = np.zeros(hsv.shape[:2], np.uint8)
            for lower, upper in ranges:
                mask |= cv2.inRange(hsv, np.array(lower, np.uint8), np.array(upper, np.uint8))
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for contour in sorted(contours, key=cv2.contourArea, reverse=True)[:10]:
                area = float(cv2.contourArea(contour))
                moments = cv2.moments(contour)
                if area < self.min_area_px or not moments["m00"]:
                    continue
                center = Point2D(moments["m10"] / moments["m00"], moments["m01"] / moments["m00"])
                detections.append(CylinderDetection(color, center, area, min(1.0, area / 5000.0)))
        return detections

