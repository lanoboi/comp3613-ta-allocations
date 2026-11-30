import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.course import Course
from app.seed import seed

client = TestClient(app)


@pytest.fixture(autouse=True)
def fresh_db():
    seed(reset=True)


def find(courses, code):
    for c in courses:
        if c["code"] == code:
            return c
    return None


def test_courses_show_special_needs():
    courses = client.get("/api/courses").json()["courses"]
    assert find(courses, "COMP3613")["special_needs"] == "group project marking"
    assert find(courses, "COMP2602")["special_needs"] == "lab supervision"


def test_course_with_no_special_needs_is_empty():
    courses = client.get("/api/courses").json()["courses"]
    assert find(courses, "COMP1601")["special_needs"] == ""


def test_special_needs_defaults_to_empty():
    course = Course(code="TEST1000", title="Test", budgeted_hours=5)
    assert course.special_needs == ""
