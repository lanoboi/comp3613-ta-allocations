import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.seed import seed

client = TestClient(app)
HOD = {"X-User-Id": "1"}
STAFF = {"X-User-Id": "2"}


@pytest.fixture(autouse=True)
def fresh_db():
    seed(reset=True)


def test_staff_can_log_in():
    r = client.post("/api/auth/login", json={"email": "staff@example.com", "password": "staff-dev"})
    assert r.status_code == 200
    assert r.json()["user"]["role"] == "staff"


def test_staff_can_view_assignments_review_and_history():
    client.post("/api/assignments/manual", headers=HOD, json={"ta_id": 2, "course_id": 2, "weekly_hours": 4})
    assert len(client.get("/api/assignments", headers=STAFF).json()["assignments"]) == 2
    assert client.get("/api/review", headers=STAFF).status_code == 200
    assert len(client.get("/api/history", headers=STAFF).json()["history"]) == 1


def test_staff_cannot_create():
    r = client.post("/api/assignments/manual", headers=STAFF, json={"ta_id": 2, "course_id": 2, "weekly_hours": 4})
    assert r.status_code == 400
    assert r.json()["detail"] == "hod only"


def test_staff_cannot_edit_or_remove():
    r = client.patch("/api/assignments/1", headers=STAFF, json={"weekly_hours": 10})
    assert r.status_code == 400
    r = client.delete("/api/assignments/1", headers=STAFF)
    assert r.status_code == 400
    assert client.get("/api/assignments").json()["assignments"][0]["weekly_hours"] == 18


def test_staff_cannot_suggest_or_confirm():
    r = client.post("/api/assignments/suggest", headers=STAFF, json={"course_id": 1, "weekly_hours": 2, "mode": "least_loaded"})
    assert r.status_code == 400
    sid = client.post("/api/assignments/suggest", headers=HOD, json={"course_id": 1, "weekly_hours": 2, "mode": "least_loaded"}).json()["suggestion_id"]
    r = client.post("/api/assignments/confirm", headers=STAFF, json={"suggestion_id": sid, "ta_id": 2})
    assert r.status_code == 400
    assert len(client.get("/api/assignments").json()["assignments"]) == 1


def test_staff_changes_are_not_in_history():
    client.post("/api/assignments/manual", headers=STAFF, json={"ta_id": 2, "course_id": 2, "weekly_hours": 4})
    assert client.get("/api/history").json()["history"] == []
