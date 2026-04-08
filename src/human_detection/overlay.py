from __future__ import annotations

import cv2
import numpy as np

from .detector import Detection
from .presence import PresenceSnapshot

OCCUPIED_COLOR = (40, 167, 69)
EMPTY_COLOR = (32, 72, 220)
TEXT_COLOR = (255, 255, 255)


def draw_overlay(
    frame: np.ndarray,
    detections: list[Detection],
    presence: PresenceSnapshot,
) -> np.ndarray:
    status_color = OCCUPIED_COLOR if presence.occupied else EMPTY_COLOR

    for detection in detections:
        x1, y1, x2, y2 = detection.bbox
        cv2.rectangle(frame, (x1, y1), (x2, y2), status_color, 2)
        label = f"{detection.label} {detection.confidence:.2f}"
        cv2.putText(
            frame,
            label,
            (x1, max(25, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            status_color,
            2,
            cv2.LINE_AA,
        )

    cv2.rectangle(frame, (0, 0), (frame.shape[1], 72), status_color, -1)
    cv2.putText(
        frame,
        presence.status_text,
        (20, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        TEXT_COLOR,
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        frame,
        f"detecciones: {len(detections)} | ciclos positivos: {presence.consecutive_positive_cycles}",
        (20, 58),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        TEXT_COLOR,
        2,
        cv2.LINE_AA,
    )

    return frame
