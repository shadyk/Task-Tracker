from pathlib import Path


def test_frontend_modal_supports_create_and_edit_flows():
    html = Path("frontend/index.html").read_text(encoding="utf-8")

    assert 'New Task' in html
    assert 'data-modal' in html
    assert 'input type="hidden"' in html
    assert 'Title is required' in html
    assert 'POST' in html and '/tasks' in html
    assert 'PATCH' in html and '/tasks/' in html
