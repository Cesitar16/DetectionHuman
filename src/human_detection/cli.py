from __future__ import annotations

import argparse
import logging
from typing import Sequence

from .camera import CameraStream
from .config import load_settings
from .main import configure_logging, run
from .model_manager import ensure_model_available

LOGGER = logging.getLogger("human_detection.cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m human_detection",
        description="Herramientas para deteccion de presencia humana en Windows.",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("run", help="Ejecuta la deteccion en vivo con la camara configurada.")
    subparsers.add_parser(
        "prepare-model",
        help="Descarga o valida el modelo YOLO configurado dentro de ./models.",
    )
    subparsers.add_parser(
        "validate-camera",
        help="Abre la camara configurada y valida que pueda leer un frame.",
    )
    return parser


def prepare_model_command() -> int:
    settings = load_settings()
    configure_logging(settings.log_level, settings.log_dir)
    model_path = ensure_model_available(
        model_reference=settings.yolo_model,
        model_dir=settings.model_dir,
        project_root=settings.project_root,
    )
    LOGGER.info("Model prepared successfully: %s", model_path)
    return 0


def validate_camera_command() -> int:
    settings = load_settings()
    configure_logging(settings.log_level, settings.log_dir)

    camera = CameraStream(
        camera_index=settings.camera_index,
        width=settings.frame_width,
        height=settings.frame_height,
    )
    camera.open()

    try:
        frame = camera.read()
        LOGGER.info(
            "Camera validated successfully. backend=%s requested=%sx%s actual=%sx%s frame=%sx%s",
            camera.backend_name or "unknown",
            settings.frame_width,
            settings.frame_height,
            camera.actual_width,
            camera.actual_height,
            frame.shape[1],
            frame.shape[0],
        )
    finally:
        camera.release()

    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    command = args.command or "run"

    try:
        if command == "prepare-model":
            return prepare_model_command()
        if command == "validate-camera":
            return validate_camera_command()
        return run()
    except Exception as exc:
        if not logging.getLogger().handlers:
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                force=True,
            )
        LOGGER.exception("Execution failed: %s", exc)
        return 1
