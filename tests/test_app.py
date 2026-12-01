import pytest
from fastapi.testclient import TestClient

from app import app


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/", {"message": "Hello from FastAPI"}),
        ("/health", {"status": "ok"}),
    ],
)
def test_endpoint(path, body):
    with TestClient(app) as client:
        response = client.get(path)

    assert response.status_code == 200
    assert response.json() == body
