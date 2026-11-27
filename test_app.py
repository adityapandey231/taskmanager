from app import app

def test_health():
    client = app.test_client()
    r = client.get("/health")
    assert r.status_code == 200

def test_api_list():
    client = app.test_client()
    assert client.get("/api/tasks").status_code == 200