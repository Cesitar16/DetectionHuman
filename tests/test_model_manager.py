from pathlib import Path

import pytest

from human_detection import model_manager
from human_detection.model_manager import ensure_model_available, resolve_model_path


def test_resolve_model_path_for_managed_model(tmp_path: Path) -> None:
    resolution = resolve_model_path("yolov8n.pt", tmp_path / "models", tmp_path)

    assert resolution.managed_by_project
    assert resolution.resolved_path == (tmp_path / "models" / "yolov8n.pt").resolve()


def test_resolve_model_path_for_explicit_relative_path(tmp_path: Path) -> None:
    resolution = resolve_model_path("custom/model.pt", tmp_path / "models", tmp_path)

    assert not resolution.managed_by_project
    assert resolution.resolved_path == (tmp_path / "custom" / "model.pt").resolve()


def test_ensure_model_available_downloads_managed_model(monkeypatch, tmp_path: Path) -> None:
    def fake_download_managed_model(model_name: str, target_path: Path) -> None:
        assert model_name == "yolov8n.pt"
        target_path.write_bytes(b"weights")

    monkeypatch.setattr(model_manager, "_download_managed_model", fake_download_managed_model)

    resolved_path = ensure_model_available("yolov8n.pt", tmp_path / "models", tmp_path)

    assert resolved_path.exists()
    assert resolved_path.read_bytes() == b"weights"


def test_ensure_model_available_rejects_missing_explicit_path(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        ensure_model_available("custom/model.pt", tmp_path / "models", tmp_path)
