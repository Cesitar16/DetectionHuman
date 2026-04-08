from __future__ import annotations

import logging
import shutil
from dataclasses import dataclass
from pathlib import Path

from ultralytics.utils.downloads import (
    GITHUB_ASSETS_NAMES,
    GITHUB_ASSETS_REPO,
    attempt_download_asset,
    get_github_assets,
    safe_download,
)

LOGGER = logging.getLogger("human_detection.model")


@dataclass(slots=True, frozen=True)
class ModelResolution:
    requested: str
    resolved_path: Path
    managed_by_project: bool


def resolve_model_path(model_reference: str, model_dir: Path, project_root: Path) -> ModelResolution:
    cleaned_reference = model_reference.strip()
    if not cleaned_reference:
        raise ValueError("YOLO_MODEL no puede estar vacio.")

    candidate = Path(cleaned_reference)
    if candidate.is_absolute():
        return ModelResolution(
            requested=cleaned_reference,
            resolved_path=candidate.resolve(),
            managed_by_project=False,
        )

    if candidate.parent != Path("."):
        return ModelResolution(
            requested=cleaned_reference,
            resolved_path=(project_root / candidate).resolve(),
            managed_by_project=False,
        )

    return ModelResolution(
        requested=cleaned_reference,
        resolved_path=(model_dir / candidate.name).resolve(),
        managed_by_project=True,
    )


def ensure_model_available(model_reference: str, model_dir: Path, project_root: Path) -> Path:
    resolution = resolve_model_path(model_reference, model_dir, project_root)
    resolution.resolved_path.parent.mkdir(parents=True, exist_ok=True)

    if resolution.resolved_path.exists():
        LOGGER.info("Using YOLO model from %s", resolution.resolved_path)
        return resolution.resolved_path

    if not resolution.managed_by_project:
        raise FileNotFoundError(
            f"No se encontro el modelo YOLO en {resolution.resolved_path}. "
            "Si defines una ruta explicita en YOLO_MODEL, el archivo debe existir."
        )

    LOGGER.info(
        "Downloading YOLO model %s into %s",
        resolution.requested,
        resolution.resolved_path,
    )
    _download_managed_model(resolution.requested, resolution.resolved_path)

    if not resolution.resolved_path.exists():
        raise FileNotFoundError(
            f"La descarga de {resolution.requested} no produjo el archivo esperado en "
            f"{resolution.resolved_path}."
        )

    LOGGER.info("YOLO model ready at %s", resolution.resolved_path)
    return resolution.resolved_path


def _download_managed_model(model_name: str, target_path: Path) -> None:
    if model_name in GITHUB_ASSETS_NAMES:
        release_tag, assets = get_github_assets(GITHUB_ASSETS_REPO)
        if model_name not in assets:
            raise FileNotFoundError(
                f"El modelo {model_name} no esta disponible en el release {release_tag} "
                f"de {GITHUB_ASSETS_REPO}."
            )

        safe_download(
            url=f"https://github.com/{GITHUB_ASSETS_REPO}/releases/download/{release_tag}/{model_name}",
            file=str(target_path),
            unzip=False,
            retry=0,
        )
        return

    downloaded_path = Path(attempt_download_asset(model_name, release="latest"))
    if not downloaded_path.exists():
        raise FileNotFoundError(
            f"Ultralytics reporto la descarga de {model_name}, pero el archivo local no existe."
        )

    if downloaded_path.resolve() != target_path.resolve():
        shutil.copy2(downloaded_path, target_path)
