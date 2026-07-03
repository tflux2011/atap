import pytest
from fastapi.testclient import TestClient

from atap.web import app

client = TestClient(app)


def test_list_traps():
    res = client.get("/api/traps")
    assert res.status_code == 200
    data = res.json()
    assert len(data) > 0
    assert {"id", "category", "prompt", "constraints"} <= set(data[0].keys())


def test_audit_runs_with_mock_models():
    res = client.post(
        "/api/audit",
        json={
            "target": "mock-target-inflate",
            "control": "mock-control",
            "runs": 1,
            "traps": ["capitalization_california"],
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert "summary" in body
    assert body["summary"]["total_trials"] == 1
    assert len(body["trials"]) == 1


def test_audit_rejects_runs_over_limit():
    res = client.post(
        "/api/audit",
        json={
            "target": "mock-target",
            "control": "mock-control",
            "runs": 9999,
            "traps": ["capitalization_california"],
        },
    )
    assert res.status_code == 422


def test_audit_rejects_empty_traps():
    res = client.post(
        "/api/audit",
        json={
            "target": "mock-target",
            "control": "mock-control",
            "runs": 1,
            "traps": [],
        },
    )
    assert res.status_code == 422


def test_audit_rejects_unknown_trap_ids():
    res = client.post(
        "/api/audit",
        json={
            "target": "mock-target",
            "control": "mock-control",
            "runs": 1,
            "traps": ["does-not-exist"],
        },
    )
    assert res.status_code == 400
