from pathlib import Path

from human_detection.config import load_settings


def test_load_settings_creates_runtime_directories(monkeypatch, tmp_path: Path) -> None:
    model_dir = tmp_path / "models"
    snapshot_dir = tmp_path / "snapshots"
    log_dir = tmp_path / "logs"

    monkeypatch.setenv("MODEL_DIR", str(model_dir))
    monkeypatch.setenv("SNAPSHOT_DIR", str(snapshot_dir))
    monkeypatch.setenv("LOG_DIR", str(log_dir))
    monkeypatch.setenv("YOLO_MODEL", "yolov8n.pt")

    settings = load_settings()

    assert settings.model_dir == model_dir
    assert settings.snapshot_dir == snapshot_dir
    assert settings.log_dir == log_dir
    assert settings.yolo_model == "yolov8n.pt"
    assert settings.model_dir.exists()
    assert settings.snapshot_dir.exists()
    assert settings.log_dir.exists()
