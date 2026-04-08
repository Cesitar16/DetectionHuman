from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def _get_bool(key: str, default: bool) -> bool:
    raw_value = os.getenv(key)
    if raw_value is None:
        return default
    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


def _get_int(key: str, default: int) -> int:
    raw_value = os.getenv(key)
    if raw_value is None:
        return default
    return int(raw_value)


def _get_float(key: str, default: float) -> float:
    raw_value = os.getenv(key)
    if raw_value is None:
        return default
    return float(raw_value)


def _resolve_project_path(raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


@dataclass(slots=True)
class Settings:
    project_root: Path
    camera_index: int
    frame_width: int
    frame_height: int
    detection_every_n_frames: int
    person_confidence: float
    presence_confirm_frames: int
    absence_confirm_seconds: float
    yolo_model: str
    model_dir: Path
    show_window: bool
    save_snapshots: bool
    snapshot_dir: Path
    log_dir: Path
    log_level: str
    window_title: str = "Detection Human"


def load_settings() -> Settings:
    model_dir = _resolve_project_path(os.getenv("MODEL_DIR", "models"))
    snapshot_dir = _resolve_project_path(os.getenv("SNAPSHOT_DIR", "data/snapshots"))
    log_dir = _resolve_project_path(os.getenv("LOG_DIR", "data/logs"))

    model_dir.mkdir(parents=True, exist_ok=True)
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    return Settings(
        project_root=PROJECT_ROOT,
        camera_index=_get_int("CAMERA_INDEX", 0),
        frame_width=max(1, _get_int("FRAME_WIDTH", 1280)),
        frame_height=max(1, _get_int("FRAME_HEIGHT", 720)),
        detection_every_n_frames=max(1, _get_int("DETECTION_EVERY_N_FRAMES", 3)),
        person_confidence=min(max(_get_float("PERSON_CONFIDENCE", 0.55), 0.0), 1.0),
        presence_confirm_frames=max(1, _get_int("PRESENCE_CONFIRM_FRAMES", 3)),
        absence_confirm_seconds=max(0.0, _get_float("ABSENCE_CONFIRM_SECONDS", 2.5)),
        yolo_model=os.getenv("YOLO_MODEL", "yolov8n.pt"),
        model_dir=model_dir,
        show_window=_get_bool("SHOW_WINDOW", True),
        save_snapshots=_get_bool("SAVE_SNAPSHOTS", False),
        snapshot_dir=snapshot_dir,
        log_dir=log_dir,
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
