import pytest
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# POST /tasks
# ---------------------------------------------------------------------------

def test_create_task_valid_returns_201_with_full_body(client: TestClient):
    r = client.post("/tasks", json={"title": "Buy milk"})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Buy milk"
    assert body["status"] == "ToDo"
    assert body["priority"] == "Medium"
    assert body["description"] == ""
    assert body["assignee"] is None
    assert "id" in body
    assert "created_at" in body
    assert "updated_at" in body


def test_create_task_missing_title_returns_422(client: TestClient):
    r = client.post("/tasks", json={"priority": "High"})
    assert r.status_code == 422


def test_create_task_blank_title_returns_422(client: TestClient):
    r = client.post("/tasks", json={"title": "   "})
    assert r.status_code == 422
    assert "blank" in r.json()["detail"][0]["msg"].lower()


def test_create_task_invalid_priority_returns_422(client: TestClient):
    r = client.post("/tasks", json={"title": "Valid title", "priority": "Critical"})
    assert r.status_code == 422


def test_create_task_unknown_field_returns_422(client: TestClient):
    r = client.post("/tasks", json={"title": "Valid title", "color": "red"})
    assert r.status_code == 422


# ---------------------------------------------------------------------------
# GET /tasks
# ---------------------------------------------------------------------------

def test_list_tasks_empty_returns_200_and_empty_list(client: TestClient):
    r = client.get("/tasks")
    assert r.status_code == 200
    assert r.json() == []


def test_list_tasks_filter_by_status_no_match_returns_200_and_empty_list(client: TestClient):
    client.post("/tasks", json={"title": "A task"})  # default status: ToDo
    r = client.get("/tasks", params={"status": "InProgress"})
    assert r.status_code == 200
    assert r.json() == []


def test_list_tasks_filter_by_priority_returns_only_matches(client: TestClient):
    client.post("/tasks", json={"title": "Low task", "priority": "Low"})
    client.post("/tasks", json={"title": "High task", "priority": "High"})
    r = client.get("/tasks", params={"priority": "High"})
    assert r.status_code == 200
    results = r.json()
    assert len(results) == 1
    assert results[0]["priority"] == "High"


# ---------------------------------------------------------------------------
# GET /tasks/{id}
# ---------------------------------------------------------------------------

def test_get_task_by_id_returns_task(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    r = client.get(f"/tasks/{task_id}")
    assert r.status_code == 200
    assert r.json()["id"] == task_id
    assert r.json()["title"] == "fixture task"


def test_get_task_by_id_not_found_returns_404_with_detail(client: TestClient):
    r = client.get("/tasks/nonexistent-id-999")
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()


# ---------------------------------------------------------------------------
# PATCH /tasks/{id}
# ---------------------------------------------------------------------------

def test_patch_partial_update_keeps_other_fields(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    r = client.patch(f"/tasks/{task_id}", json={"title": "Updated title"})
    assert r.status_code == 200
    body = r.json()
    assert body["title"] == "Updated title"
    assert body["status"] == created_task["status"]
    assert body["priority"] == created_task["priority"]
    assert body["assignee"] == created_task["assignee"]


def test_patch_not_found_returns_404(client: TestClient):
    r = client.patch("/tasks/nonexistent-id-999", json={"title": "Ghost"})
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()


def test_patch_valid_transition_todo_to_inprogress_returns_200(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    assert created_task["status"] == "ToDo"
    r = client.patch(f"/tasks/{task_id}", json={"status": "InProgress"})
    assert r.status_code == 200
    assert r.json()["status"] == "InProgress"


def test_patch_invalid_transition_todo_to_done_returns_422(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    assert created_task["status"] == "ToDo"
    r = client.patch(f"/tasks/{task_id}", json={"status": "Done"})
    assert r.status_code == 422
    assert "Invalid status transition" in r.json()["detail"]


def test_patch_same_status_returns_200_and_keeps_status(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    assert created_task["status"] == "ToDo"
    r = client.patch(f"/tasks/{task_id}", json={"status": "ToDo"})
    assert r.status_code == 200
    assert r.json()["status"] == "ToDo"


def test_patch_invalid_transition_done_to_todo_returns_422(client: TestClient):
    r = client.post("/tasks", json={"title": "Completed task", "status": "Done"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r = client.patch(f"/tasks/{task_id}", json={"status": "ToDo"})
    assert r.status_code == 422
    assert "Invalid status transition" in r.json()["detail"]


def test_patch_empty_json_body_returns_200_and_leaves_task_unchanged(client: TestClient):
    r = client.post("/tasks", json={"title": "Existing task"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r = client.patch(f"/tasks/{task_id}", json={})
    assert r.status_code == 200
    assert r.json()["id"] == task_id
    assert r.json()["title"] == "Existing task"


# ---------------------------------------------------------------------------
# DELETE /tasks/{id}
# ---------------------------------------------------------------------------

def test_delete_existing_returns_204_no_body(client: TestClient, created_task: dict):
    task_id = created_task["id"]
    r = client.delete(f"/tasks/{task_id}")
    assert r.status_code == 204
    assert r.content == b""


def test_delete_missing_returns_404(client: TestClient):
    r = client.delete("/tasks/nonexistent-id-999")
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()
