from fastapi.testclient import TestClient

from app.main import app


def test_health():
	client = TestClient(app)
	r = client.get("/health")
	assert r.status_code == 200
	js = r.json()
	assert js["status"] == "ok"


