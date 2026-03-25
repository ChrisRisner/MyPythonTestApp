import json

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    data_file = tmp_path / "test_users.json"
    app = create_app(test_config={
        "TESTING": True,
        "DATA_FILE": str(data_file),
    })
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_users(app):
    """Pre-populate the data file with sample users for testing."""
    sample = [
        {
            "id": "test-id-1",
            "username": "jdoe",
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "location": "Seattle, WA",
            "department": "Engineering",
        },
        {
            "id": "test-id-2",
            "username": "bsmith",
            "first_name": "Bob",
            "last_name": "Smith",
            "email": "bob@example.com",
            "location": "Portland, OR",
            "department": "Design",
        },
    ]
    data_file = app.config["DATA_FILE"]
    with open(data_file, "w") as f:
        json.dump(sample, f)
    return sample
