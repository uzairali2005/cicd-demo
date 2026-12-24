from app import app


def test_health():
    response = app.test_client().get("/health")

    assert response.status_code == 503
    assert response.json == {"status": "unhealthy"}


def test_dashboard():
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"html" in response.data.lower()


def test_search_tasks():
    client = app.test_client()

    client.post("/add", data={
        "title": "SearchDemoTask",
        "category": "University",
        "priority": "High"
    })

    response = client.get("/?search=SearchDemoTask")

    assert response.status_code == 200
    assert b"SearchDemoTask" in response.data
