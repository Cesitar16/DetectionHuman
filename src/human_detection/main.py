from __future__ import annotations

import logging
from pathlib import Path
import time

import cv2

from .camera import CameraStream
from .config import Settings, load_settings
from .detector import Detection, PersonDetector
from .model_manager import ensure_model_available
from .overlay import draw_overlay
from .presence import PresenceSnapshot, PresenceTracker

LOGGER = logging.getLogger("human_detection")


def configure_logging(level_name: str, log_dir: Path) -> None:
    level = getattr(logging, level_name.upper(), logging.INFO)
    log_path = log_dir / "human_detection.log"
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_path, encoding="utf-8"),
        ],
        force=True,
    )


def save_snapshot(settings: Settings, frame_index: int, frame) -> None:
    snapshot_path = settings.snapshot_dir / f"occupied_{frame_index:06d}.jpg"
    cv2.imwrite(str(snapshot_path), frame)
    LOGGER.info("Snapshot saved to %s", snapshot_path)


def run() -> int:
    settings = load_settings()
    configure_logging(settings.log_level, settings.log_dir)

    LOGGER.info(
        "Starting human detection on Windows with model=%s, camera_index=%s",
        settings.yolo_model,
        settings.camera_index,
    )
    LOGGER.info("Runtime folders: models=%s snapshots=%s logs=%s", settings.model_dir, settings.snapshot_dir, settings.log_dir)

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

    try:
        camera.open()
        LOGGER.info(
            "Camera opened successfully. backend=%s requested=%sx%s actual=%sx%s",
            camera.backend_name or "unknown",
            settings.frame_width,
            settings.frame_height,
            camera.actual_width,
            camera.actual_height,
        )

        model_path = ensure_model_available(
            model_reference=settings.yolo_model,
            model_dir=settings.model_dir,
            project_root=settings.project_root,
        )
        detector = PersonDetector(
            model_name=str(model_path),
            confidence_threshold=settings.person_confidence,
        )
        LOGGER.info("Loaded YOLO model from %s", model_path)

        if settings.show_window:
            LOGGER.info("Press 'q' or 'Esc' to exit the live window.")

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
