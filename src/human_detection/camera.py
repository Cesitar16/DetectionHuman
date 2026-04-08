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

    def open(self) -> None:
        backend = cv2.CAP_DSHOW if sys.platform.startswith("win") else cv2.CAP_ANY
        self._capture = cv2.VideoCapture(self.camera_index, backend)
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

        if not self._capture.isOpened():
            raise RuntimeError(
                f"No se pudo abrir la camara con indice {self.camera_index}. "
                "Verifica que exista y no este ocupada por otra aplicacion."
            )

    def read(self) -> np.ndarray:
        if self._capture is None:
            raise RuntimeError("La camara no esta abierta.")

        success, frame = self._capture.read()
        if not success or frame is None:
            raise RuntimeError("No se pudo leer un frame desde la camara.")

        return frame

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None
