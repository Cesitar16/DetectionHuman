from __future__ import annotations

import logging
import time

import cv2

from .camera import CameraStream
from .config import Settings, load_settings
from .detector import Detection, PersonDetector
from .overlay import draw_overlay
from .presence import PresenceSnapshot, PresenceTracker

LOGGER = logging.getLogger("human_detection")


def configure_logging(level_name: str) -> None:
    level = getattr(logging, level_name.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def save_snapshot(settings: Settings, frame_index: int, frame) -> None:
    snapshot_path = settings.snapshot_dir / f"occupied_{frame_index:06d}.jpg"
    cv2.imwrite(str(snapshot_path), frame)
    LOGGER.info("Snapshot saved to %s", snapshot_path)


def run() -> int:
    settings = load_settings()
    configure_logging(settings.log_level)

    LOGGER.info(
        "Starting human detection with model=%s, camera_index=%s",
        settings.yolo_model,
        settings.camera_index,
    )

    detector = PersonDetector(
        model_name=settings.yolo_model,
        confidence_threshold=settings.person_confidence,
    )
    camera = CameraStream(
        camera_index=settings.camera_index,
        width=settings.frame_width,
        height=settings.frame_height,
    )
    presence_tracker = PresenceTracker(
        confirm_frames=settings.presence_confirm_frames,
        absence_seconds=settings.absence_confirm_seconds,
    )

    latest_detections: list[Detection] = []
    presence_snapshot: PresenceSnapshot = presence_tracker.snapshot(now=time.monotonic())
    frame_index = 0

    camera.open()

    try:
        while True:
            frame = camera.read()
            frame_index += 1
            now = time.monotonic()

            should_run_detection = (
                frame_index == 1
                or frame_index % settings.detection_every_n_frames == 0
            )

            if should_run_detection:
                latest_detections = detector.detect(frame)
                presence_snapshot = presence_tracker.update(
                    person_count=len(latest_detections),
                    now=now,
                )

                if presence_snapshot.changed:
                    LOGGER.info("Presence state changed to %s", presence_snapshot.status_text)

                if (
                    settings.save_snapshots
                    and presence_snapshot.changed
                    and presence_snapshot.occupied
                ):
                    save_snapshot(settings, frame_index, frame)
            else:
                presence_snapshot = presence_tracker.snapshot(now=now)

            output_frame = draw_overlay(frame.copy(), latest_detections, presence_snapshot)

            if settings.show_window:
                cv2.imshow(settings.window_title, output_frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (27, ord("q")):
                    break
    except KeyboardInterrupt:
        LOGGER.info("Execution interrupted by user.")
    finally:
        camera.release()
        cv2.destroyAllWindows()

    return 0


def main() -> None:
    raise SystemExit(run())
