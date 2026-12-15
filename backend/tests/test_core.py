"""Lightweight unit tests for deterministic export helpers."""
import importlib.util
from pathlib import Path
MODULE = Path(__file__).parents[1] / "app.py"
spec = importlib.util.spec_from_file_location("shivaay_api", MODULE)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)

def test_srt_time_formats_hours_minutes_seconds_and_ms():
    assert api.srt_time(0) == "00:00:00,000"
    assert api.srt_time(65.432) == "00:01:05,432"
    assert api.srt_time(3661.007) == "01:01:01,007"

def test_safe_project_id_rejects_path_traversal():
    try:
        api.safe_project_id("../outside")
    except Exception as exc:
        assert getattr(exc, "status_code", None) == 400
    else:
        raise AssertionError("Path traversal id was accepted")
