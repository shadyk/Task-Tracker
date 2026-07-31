from pathlib import Path


def test_frontend_supports_drag_and_drop_status_updates():
    html = Path("frontend/index.html").read_text(encoding="utf-8")

    assert 'setAttribute("data-task-id"' in html
    assert 'setAttribute("draggable"' in html
    assert "PATCH" in html
    assert '"status": targetStatus' in html
    assert "dragover" in html and "drop" in html
