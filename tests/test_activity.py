from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_log(client: TestClient) -> list[dict]:
    r = client.get("/activity")
    assert r.status_code == 200
    return r.json()


def _get_task_log(client: TestClient, task_id: str) -> list[dict]:
    r = client.get(f"/tasks/{task_id}/activity")
    assert r.status_code == 200
    return r.json()


def _create_task(client: TestClient, title: str = "Test task", **kwargs) -> dict:
    payload = {"title": title, **kwargs}
    r = client.post("/tasks", json=payload)
    assert r.status_code == 201
    return r.json()


# ---------------------------------------------------------------------------
# GET /activity — empty state
# ---------------------------------------------------------------------------

def test_activity_log_empty_on_startup(client: TestClient):
    log = _get_log(client)
    assert log == []


# ---------------------------------------------------------------------------
# CREATE events
# ---------------------------------------------------------------------------

def test_create_task_logs_created_event(client: TestClient):
    task = _create_task(client, "Buy milk")
    log = _get_log(client)

    assert len(log) == 1
    entry = log[0]
    assert entry["event_type"] == "created"
    assert entry["task_id"] == task["id"]
    assert entry["task_title"] == "Buy milk"
    assert "timestamp" in entry
    assert "id" in entry


def test_create_task_created_event_has_no_status_fields(client: TestClient):
    _create_task(client)
    entry = _get_log(client)[0]
    assert entry["from_status"] is None
    assert entry["to_status"] is None
    assert entry["changed_fields"] is None


def test_create_multiple_tasks_logs_one_event_each(client: TestClient):
    _create_task(client, "Task A")
    _create_task(client, "Task B")
    log = _get_log(client)
    assert len(log) == 2
    assert all(e["event_type"] == "created" for e in log)


def test_create_event_log_is_newest_first(client: TestClient):
    _create_task(client, "First")
    _create_task(client, "Second")
    log = _get_log(client)
    assert log[0]["task_title"] == "Second"
    assert log[1]["task_title"] == "First"


# ---------------------------------------------------------------------------
# UPDATE events (non-status field changes)
# ---------------------------------------------------------------------------

def test_update_task_logs_updated_event(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"title": "Updated title"})

    log = _get_log(client)
    update_entries = [e for e in log if e["event_type"] == "updated"]
    assert len(update_entries) == 1
    entry = update_entries[0]
    assert entry["task_id"] == task_id
    assert "title" in entry["changed_fields"]


def test_update_multiple_fields_lists_all_in_changed_fields(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"title": "New title", "priority": "High"})

    entry = next(e for e in _get_log(client) if e["event_type"] == "updated")
    assert set(entry["changed_fields"]) == {"title", "priority"}


def test_update_event_has_no_status_transition_fields(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"title": "Changed"})

    entry = next(e for e in _get_log(client) if e["event_type"] == "updated")
    assert entry["from_status"] is None
    assert entry["to_status"] is None


def test_empty_patch_does_not_log_event(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={})

    log = _get_log(client)
    # Only the "created" event from the fixture should exist
    assert len(log) == 1
    assert log[0]["event_type"] == "created"


# ---------------------------------------------------------------------------
# STATUS CHANGED events
# ---------------------------------------------------------------------------

def test_status_change_logs_status_changed_event(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"status": "InProgress"})

    entries = [e for e in _get_log(client) if e["event_type"] == "status_changed"]
    assert len(entries) == 1
    entry = entries[0]
    assert entry["task_id"] == task_id
    assert entry["from_status"] == "ToDo"
    assert entry["to_status"] == "InProgress"
    assert "timestamp" in entry


def test_status_change_includes_status_in_changed_fields(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"status": "InProgress"})

    entry = next(e for e in _get_log(client) if e["event_type"] == "status_changed")
    assert "status" in entry["changed_fields"]


def test_invalid_status_transition_does_not_log_event(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    r = client.patch(f"/tasks/{task_id}", json={"status": "Done"})
    assert r.status_code == 422

    log = _get_log(client)
    # Only the "created" event should exist — invalid transition must not be logged
    assert len(log) == 1
    assert log[0]["event_type"] == "created"


def test_same_status_patch_does_not_log_status_changed_event(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"status": "ToDo"})

    entries = [e for e in _get_log(client) if e["event_type"] == "status_changed"]
    assert len(entries) == 0


# ---------------------------------------------------------------------------
# DELETE events
# ---------------------------------------------------------------------------

def test_delete_task_logs_deleted_event(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    title = created_task["title"]
    r = client.delete(f"/tasks/{task_id}")
    assert r.status_code == 204

    entries = [e for e in _get_log(client) if e["event_type"] == "deleted"]
    assert len(entries) == 1
    entry = entries[0]
    assert entry["task_id"] == task_id
    assert entry["task_title"] == title


def test_deleted_entry_remains_in_global_log(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.delete(f"/tasks/{task_id}")

    log = _get_log(client)
    deleted_entries = [e for e in log if e["event_type"] == "deleted"]
    assert len(deleted_entries) == 1
    assert deleted_entries[0]["task_id"] == task_id


def test_delete_event_has_no_status_transition_fields(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.delete(f"/tasks/{task_id}")

    entry = next(e for e in _get_log(client) if e["event_type"] == "deleted")
    assert entry["from_status"] is None
    assert entry["to_status"] is None
    assert entry["changed_fields"] is None


# ---------------------------------------------------------------------------
# Per-task activity endpoint
# ---------------------------------------------------------------------------

def test_per_task_activity_returns_only_that_tasks_events(client: TestClient):
    task_a = _create_task(client, "Task A")
    task_b = _create_task(client, "Task B")
    client.patch(f"/tasks/{task_a['id']}", json={"title": "Task A updated"})

    log_a = _get_task_log(client, task_a["id"])
    assert all(e["task_id"] == task_a["id"] for e in log_a)
    assert len(log_a) == 2  # created + updated

    log_b = _get_task_log(client, task_b["id"])
    assert len(log_b) == 1  # created only


def test_per_task_activity_is_newest_first(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"title": "First update"})
    client.patch(f"/tasks/{task_id}", json={"title": "Second update"})

    log = _get_task_log(client, task_id)
    assert log[0]["event_type"] == "updated"
    assert log[1]["event_type"] == "updated"
    assert log[2]["event_type"] == "created"


def test_per_task_activity_returns_404_for_deleted_task(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.delete(f"/tasks/{task_id}")

    r = client.get(f"/tasks/{task_id}/activity")
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()


def test_per_task_activity_returns_404_for_nonexistent_task(client: TestClient):
    r = client.get("/tasks/nonexistent-id-999/activity")
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()


def test_deleted_task_entry_visible_in_global_log_but_not_per_task(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    client.delete(f"/tasks/{task_id}")

    # Global log contains the deleted entry
    global_log = _get_log(client)
    assert any(e["event_type"] == "deleted" and e["task_id"] == task_id for e in global_log)

    # Per-task endpoint returns 404
    r = client.get(f"/tasks/{task_id}/activity")
    assert r.status_code == 404
