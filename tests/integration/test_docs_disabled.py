from fastapi.testclient import TestClient
from apps.api.app import create_app
from platform_core.config import reset_settings_cache

def test_docs_disabled(monkeypatch) -> None:
    monkeypatch.setenv('DOCS_ENABLED', 'false'); reset_settings_cache(); app = create_app()
    with TestClient(app) as client:
        assert client.get('/docs').status_code == 404
        assert client.get('/redoc').status_code == 404
        assert client.get('/openapi.json').status_code == 404
    reset_settings_cache()
