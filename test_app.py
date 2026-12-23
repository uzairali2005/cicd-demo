from app import app


def test_health():
    response = app.test_client().get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "healthy"}


def test_dashboard():
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"html" in response.data.lower()
