from __future__ import annotations

import sys

import cv2
import numpy as np


class CameraStream:
    def __init__(self, camera_index: int, width: int, height: int) -> None:
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self._capture: cv2.VideoCapture | None = None
        self._prefetched_frame: np.ndarray | None = None
        self.backend_name: str | None = None
        self.actual_width = 0
        self.actual_height = 0

    def open(self) -> None:
        capture_errors: list[str] = []

        for backend_name, backend in _candidate_backends():
            capture = cv2.VideoCapture(self.camera_index, backend)
            capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

            if not capture.isOpened():
                capture.release()
                capture_errors.append(f"{backend_name}: open failed")
                continue

            success, frame = capture.read()
            if not success or frame is None:
                capture.release()
                capture_errors.append(f"{backend_name}: frame read failed")
                continue

            self._capture = capture
            self._prefetched_frame = frame
            self.backend_name = backend_name
            self.actual_width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.actual_height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return

        raise RuntimeError(
            f"No se pudo abrir la camara con indice {self.camera_index}. "
            "Verifica que exista, que no este ocupada por otra aplicacion y prueba "
            f"con otro CAMERA_INDEX. Intentos: {', '.join(capture_errors)}"
        )

    def read(self) -> np.ndarray:
        if self._capture is None:
            raise RuntimeError("La camara no esta abierta.")

        if self._prefetched_frame is not None:
            frame = self._prefetched_frame
            self._prefetched_frame = None
            return frame

        success, frame = self._capture.read()
        if not success or frame is None:
            raise RuntimeError("No se pudo leer un frame desde la camara.")

        return frame

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None
            self._prefetched_frame = None


def _candidate_backends() -> list[tuple[str, int]]:
    if sys.platform.startswith("win"):
        return [
            ("DirectShow", cv2.CAP_DSHOW),
            ("MediaFoundation", cv2.CAP_MSMF),
            ("Any", cv2.CAP_ANY),
        ]
    return [("Any", cv2.CAP_ANY)]
