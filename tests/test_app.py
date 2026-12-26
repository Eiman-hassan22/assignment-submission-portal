
import pytest
from app import app


@pytest.fixture
def client(tmp_path):
    app.config["TESTING"] = True
    app.config["DATA_DIR"] = tmp_path

    with app.test_client() as test_client:
        yield test_client


def test_complete_details_and_valid_url_are_saved(client):
    response = client.post("/submit", data={
        "name": "Ali",
        "registration_number": "FA23-BSE-001",
        "assignment_title": "DevOps Assignment",
        "submission_url": "https://github.com/ali/assignment"
    })

    assert response.status_code == 200
    assert b"Assignment submitted successfully" in response.data

    page = client.get("/")
    assert b"Ali" in page.data
    assert b"FA23-BSE-001" in page.data


def test_missing_registration_number_is_rejected(client):
    response = client.post("/submit", data={
        "name": "Ali",
        "registration_number": "",
        "assignment_title": "DevOps Assignment",
        "submission_url": "https://github.com/ali/assignment"
    })

    assert response.status_code == 400
    assert b"Registration Number is required." in response.data


def test_invalid_submission_url_is_rejected_and_not_saved(client):
    response = client.post("/submit", data={
        "name": "Ali",
        "registration_number": "FA23-BSE-001",
        "assignment_title": "DevOps Assignment",
        "submission_url": "invalid-url"
    })

    assert response.status_code == 400
    assert b"valid HTTP or HTTPS" in response.data

    page = client.get("/")
    assert b"Ali" not in page.data
