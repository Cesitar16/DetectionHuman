from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from ultralytics import YOLO


@dataclass(slots=True, frozen=True)
class Detection:
    label: str
    confidence: float
    bbox: tuple[int, int, int, int]


class PersonDetector:
    def __init__(self, model_name: str, confidence_threshold: float) -> None:
        self.model = YOLO(model_name)
        self.confidence_threshold = confidence_threshold

    def detect(self, frame: np.ndarray) -> list[Detection]:
        detections: list[Detection] = []
        results = self.model(frame, verbose=False)

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for box in boxes:
                class_id = int(box.cls[0].item())
                label = _resolve_label(self.model.names, class_id)

                if label != "person":
                    continue

                confidence = float(box.conf[0].item())
                if confidence < self.confidence_threshold:
                    continue

                x1, y1, x2, y2 = [int(value) for value in box.xyxy[0].tolist()]
                detections.append(
                    Detection(
                        label=label,
                        confidence=confidence,
                        bbox=(x1, y1, x2, y2),
                    )
                )

        return detections


def _resolve_label(names: Any, class_id: int) -> str:
    if isinstance(names, dict):
        return str(names.get(class_id, class_id))
    return str(names[class_id])
