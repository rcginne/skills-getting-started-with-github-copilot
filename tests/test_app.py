from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    original_activities = deepcopy(activities)
    with TestClient(app) as test_client:
        yield test_client
    activities.clear()
    activities.update(original_activities)


def test_get_activities_returns_all_activities(client):
    # Arrange
    expected_activity_names = set(activities)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert set(response.json()) == expected_activity_names


def test_signup_adds_student_to_activity(client):
    # Arrange
    activity_name = "Chess Club"
    email = "new.student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    assert email in activities[activity_name]["participants"]


@pytest.mark.parametrize(
    ("activity_name", "email", "expected_status", "expected_detail"),
    [
        (
            "Chess Club",
            "michael@mergington.edu",
            400,
            "Student already signed up for this activity",
        ),
        ("Unknown Activity", "student@mergington.edu", 404, "Activity not found"),
    ],
)
def test_signup_returns_error_for_invalid_request(
    client, activity_name, email, expected_status, expected_detail
):
    # Arrange
    signup_url = f"/activities/{activity_name}/signup"

    # Act
    response = client.post(signup_url, params={"email": email})

    # Assert
    assert response.status_code == expected_status
    assert response.json() == {"detail": expected_detail}


def test_unregister_removes_student_from_activity(client):
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {activity_name}"
    }
    assert email not in activities[activity_name]["participants"]


@pytest.mark.parametrize(
    ("activity_name", "email", "expected_status", "expected_detail"),
    [
        ("Unknown Activity", "student@mergington.edu", 404, "Activity not found"),
        (
            "Chess Club",
            "not.signed.up@mergington.edu",
            404,
            "Student is not signed up for this activity",
        ),
    ],
)
def test_unregister_returns_error_for_invalid_request(
    client, activity_name, email, expected_status, expected_detail
):
    # Arrange
    unregister_url = f"/activities/{activity_name}/signup"

    # Act
    response = client.delete(unregister_url, params={"email": email})

    # Assert
    assert response.status_code == expected_status
    assert response.json() == {"detail": expected_detail}
