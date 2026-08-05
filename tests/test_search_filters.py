"""
Feature 2 — Search + Combined Filters
Tests for GET /tasks with q, assignee, status, and priority query params.
All filtering is applied in storage.get_all_tasks(); routes are pass-through.
"""
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _create(client: TestClient, **kwargs) -> dict:
    payload = {"title": "Default title", **kwargs}
    r = client.post("/tasks", json=payload)
    assert r.status_code == 201
    return r.json()


def _get(client: TestClient, **params) -> list[dict]:
    r = client.get("/tasks", params=params)
    assert r.status_code == 200
    return r.json()


def _titles(tasks: list[dict]) -> set[str]:
    return {t["title"] for t in tasks}


# ---------------------------------------------------------------------------
# Baseline
# ---------------------------------------------------------------------------

def test_no_filters_returns_all_tasks(client: TestClient):
    _create(client, title="Task A")
    _create(client, title="Task B")
    assert len(_get(client)) == 2


# ---------------------------------------------------------------------------
# Free-text search — q param
# ---------------------------------------------------------------------------

def test_q_matches_title_substring(client: TestClient):
    _create(client, title="Fix login bug")
    _create(client, title="Write release notes")
    results = _get(client, q="login")
    assert _titles(results) == {"Fix login bug"}


def test_q_matches_description_substring(client: TestClient):
    _create(client, title="Task A", description="OAuth flow broken")
    _create(client, title="Task B", description="Deploy pipeline")
    results = _get(client, q="oauth")
    assert _titles(results) == {"Task A"}


def test_q_is_case_insensitive(client: TestClient):
    _create(client, title="Fix Login Bug")
    results = _get(client, q="LOGIN")
    assert len(results) == 1
    results = _get(client, q="login")
    assert len(results) == 1
    results = _get(client, q="Login")
    assert len(results) == 1


def test_q_matches_both_title_and_description(client: TestClient):
    _create(client, title="API refactor", description="cleanup endpoints")
    _create(client, title="cleanup old logs", description="remove stale files")
    results = _get(client, q="cleanup")
    assert _titles(results) == {"API refactor", "cleanup old logs"}


def test_q_no_match_returns_empty_list(client: TestClient):
    _create(client, title="Fix login bug")
    results = _get(client, q="zzznomatch")
    assert results == []


def test_q_empty_storage_returns_empty_list(client: TestClient):
    results = _get(client, q="anything")
    assert results == []


def test_q_partial_word_matches(client: TestClient):
    _create(client, title="authentication service")
    results = _get(client, q="auth")
    assert len(results) == 1


def test_q_multi_word_phrase_matches_substring(client: TestClient):
    _create(client, title="Fix the broken OAuth flow")
    results = _get(client, q="broken oauth")
    assert len(results) == 1


# ---------------------------------------------------------------------------
# Assignee filter
# ---------------------------------------------------------------------------

def test_assignee_filter_exact_match(client: TestClient):
    _create(client, title="Task A", assignee="Alice")
    _create(client, title="Task B", assignee="Bob")
    results = _get(client, assignee="Alice")
    assert _titles(results) == {"Task A"}


def test_assignee_filter_is_case_insensitive(client: TestClient):
    _create(client, title="Task A", assignee="Alice")
    _create(client, title="Task B", assignee="alice")
    _create(client, title="Task C", assignee="ALICE")
    # all three variants must be returned when querying any casing
    assert len(_get(client, assignee="alice")) == 3
    assert len(_get(client, assignee="ALICE")) == 3
    assert len(_get(client, assignee="Alice")) == 3


def test_assignee_filter_excludes_unassigned_tasks(client: TestClient):
    _create(client, title="Assigned", assignee="Alice")
    _create(client, title="Unassigned")
    results = _get(client, assignee="Alice")
    assert _titles(results) == {"Assigned"}


def test_assignee_filter_no_match_returns_empty(client: TestClient):
    _create(client, title="Task A", assignee="Alice")
    results = _get(client, assignee="Charlie")
    assert results == []


def test_assignee_filter_is_exact_not_substring(client: TestClient):
    # "Ali" must NOT match assignee "Alice"
    _create(client, title="Task A", assignee="Alice")
    results = _get(client, assignee="Ali")
    assert results == []


# ---------------------------------------------------------------------------
# Combined: assignee + priority
# ---------------------------------------------------------------------------

def test_assignee_and_priority_returns_intersection(client: TestClient):
    _create(client, title="Alice High",   assignee="Alice", priority="High")
    _create(client, title="Alice Medium", assignee="Alice", priority="Medium")
    _create(client, title="Bob High",     assignee="Bob",   priority="High")

    results = _get(client, assignee="Alice", priority="High")
    assert _titles(results) == {"Alice High"}


def test_assignee_and_priority_case_insensitive_assignee(client: TestClient):
    _create(client, title="Alice High", assignee="alice", priority="High")
    results = _get(client, assignee="ALICE", priority="High")
    assert len(results) == 1


def test_assignee_and_priority_no_match_returns_empty(client: TestClient):
    _create(client, title="Alice Low", assignee="Alice", priority="Low")
    results = _get(client, assignee="Alice", priority="High")
    assert results == []


def test_assignee_and_priority_unassigned_excluded(client: TestClient):
    _create(client, title="Unassigned High", priority="High")
    results = _get(client, assignee="Alice", priority="High")
    assert results == []


# ---------------------------------------------------------------------------
# Combined: status + q
# ---------------------------------------------------------------------------

def test_status_and_q_returns_intersection(client: TestClient):
    _create(client, title="Deploy to staging")                                    # ToDo
    _create(client, title="Deploy to production", status="InProgress")
    _create(client, title="Write deploy docs")                                    # ToDo

    results = _get(client, status="ToDo", q="deploy")
    assert _titles(results) == {"Deploy to staging", "Write deploy docs"}


def test_status_and_q_excludes_wrong_status(client: TestClient):
    _create(client, title="Fix bug", status="InProgress")
    # q matches but status does not
    results = _get(client, status="ToDo", q="fix")
    assert results == []


def test_status_and_q_excludes_wrong_q(client: TestClient):
    _create(client, title="Deploy service")                                       # ToDo
    results = _get(client, status="ToDo", q="zzznomatch")
    assert results == []


def test_status_and_q_case_insensitive_q(client: TestClient):
    _create(client, title="Deploy to staging")
    assert len(_get(client, status="ToDo", q="DEPLOY")) == 1
    assert len(_get(client, status="ToDo", q="deploy")) == 1


# ---------------------------------------------------------------------------
# Triple combination: status + priority + q
# ---------------------------------------------------------------------------

def test_status_priority_and_q_returns_precise_intersection(client: TestClient):
    _create(client, title="Fix login bug",    priority="High")                    # ToDo
    _create(client, title="Fix deploy bug",   priority="High", status="InProgress")
    _create(client, title="Fix billing bug",  priority="Low")                     # ToDo

    results = _get(client, status="ToDo", priority="High", q="fix")
    assert _titles(results) == {"Fix login bug"}


# ---------------------------------------------------------------------------
# All four params combined
# ---------------------------------------------------------------------------

def test_all_four_params_combined(client: TestClient):
    _create(client, title="Fix auth bug",    assignee="Alice", priority="High")   # ToDo
    _create(client, title="Fix cache bug",   assignee="Alice", priority="High", status="InProgress")
    _create(client, title="Fix billing bug", assignee="Bob",   priority="High")   # ToDo
    _create(client, title="Fix auth test",   assignee="Alice", priority="Low")    # ToDo

    results = _get(client, status="ToDo", priority="High", assignee="alice", q="auth")
    assert _titles(results) == {"Fix auth bug"}
