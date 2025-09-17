import os

import pytest
from unittest.mock import MagicMock, patch
from app import create_app
from config import TestingConfig
import app.jobs as jobs
import app.routes

@pytest.fixture
def app():
    os.environ['FLASK_ENV'] = 'testing'
    os.environ['SQLALCHEMY_DATABASE_URI'] = "sqlite:///:memory:"
    # Create the app using the testing config
    app = create_app(config_class=TestingConfig)

    app.config['TESTING'] = True

    yield app

@pytest.fixture(autouse=True)
def patch_create_app(monkeypatch):
    # Patch jobs.create_app so that it always uses TestingConfig
    monkeypatch.setattr(jobs, "create_app", lambda: create_app(config_class=TestingConfig))

@pytest.fixture
def client(app):
    return app.test_client()


# Patch the Firebase authentication to always succeed
@pytest.fixture(autouse=True)
def patch_check_token():
    with patch("app.routes.auth_routes.check_token") as mock_check_token:
        mock_check_token.return_value = {"uid": "test_uid"}
        yield

@pytest.fixture(autouse=True)
def patch_firbase_auth():
    with patch("app.routes.auth_routes.auth.verify_id_token") as mock_verify:
        mock_verify.return_value = {'uid': 'test_uid'}
        yield

# Test for /generate endpoint
def test_generate_endpoint_success(client):
    # Set up a fake form submission and session values
    with client.session_transaction() as sess:
        sess["idToken"] = "fake_token"
        sess["localId"] = "test_uid"

    # Patch job_queue.enqueue to simulate enqueuing a job.
    fake_job = MagicMock()
    fake_job.get_id.return_value = "fake_job_id"
    with patch("app.routes.api_routes.job_queue.enqueue", return_value=fake_job) as mock_enqueue:
        response = client.post("/generate", data={
            "model": "ChatGPT",
            "user_prompt": "Test prompt",
            "fact_check": True,
            "web_search": True
        })
        json_data = response.get_json()
        print(response.data)
        assert response.status_code == 200
        assert json_data["success"] is True
        mock_enqueue.assert_called_once()

# Test for /get_status endpoint when job is queued
def test_get_status_queued(client):
    with client.session_transaction() as sess:
        sess["idToken"] = "fake_token"
        sess["localId"] = "test_uid"
        sess["jobId"] = "fake_job_id"
    
    # Patch Job.exists and Job.fetch to simulate a queued job.
    fake_job = MagicMock()
    fake_job.is_queued = True
    with patch("app.routes.api_routes.Job.exists", return_value=True), \
         patch("app.routes.api_routes.Job.fetch", return_value=fake_job):
        response = client.get("/get_status")
        json_data = response.get_json()
        assert response.status_code == 200
        assert json_data["success"] is False
        assert "enqueued" in json_data["message"]

# Test for /get_status endpoint when job is finished and returns a signed URL
def test_get_status_finished(client):
    with client.session_transaction() as sess:
        sess["idToken"] = "fake_token"
        sess["localId"] = "test_uid"
        sess["jobId"] = "fake_job_id"

    # Create a fake result object with a return_value containing a signed URL.
    fake_result = MagicMock()
    fake_result.return_value = "https://fake-signed-url"
    fake_job = MagicMock()
    fake_job.is_finished = True
    fake_job.is_queued = False
    fake_job.latest_result.return_value = fake_result

    with patch("app.routes.api_routes.Job.exists", return_value=True), \
         patch("app.routes.api_routes.Job.fetch", return_value=fake_job):
        response = client.get("/get_status")
        json_data = response.get_json()
        assert response.status_code == 200
        assert json_data["success"] is True
        # Ensure the signed URL is returned in the message.
        assert "https://fake-signed-url" in json_data["message"]


#test the get_history() endpoint
def test_get_history(client):
    with client.session_transaction() as sess:
        sess["idToken"] = "fake_token"
        sess["localId"] = "test_uid"
        sess["jobId"] = "fake_job_id"

    fake_history = [{
        "id":"0000",
        "nickname":"Fake Entry",
        "time_created":"00-00-00-00-00-00"
    }]

    with patch("app.routes.api_routes.get_user_history", return_value=fake_history):
        response = client.get("/get_history")
        json_data = response.get_json()
        print(json_data)
        assert response.status_code == 200
        assert json_data["message"][0]['nickname'] == 'Fake Entry'