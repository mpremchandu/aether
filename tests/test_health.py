
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_endpoint() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"service": "aether-demo", "status": "running"}


def test_metrics_endpoint() -> None:
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "aether_http_requests_total" in response.text
    assert "aether_http_request_duration_seconds" in response.text
    assert "aether_http_requests_in_progress" in response.text


def test_http_requests_are_recorded() -> None:
    client.get("/healthz")

    response = client.get("/metrics")

    assert response.status_code == 200
    assert 'route="/healthz"' in response.text
    assert 'status_code="200"' in response.text
    assert "aether_http_request_duration_seconds_count" in response.text


def test_metrics_scraping_is_not_counted_as_application_traffic() -> None:
    response = client.get("/metrics")

    assert response.status_code == 200
    assert 'route="/metrics"' not in response.text
