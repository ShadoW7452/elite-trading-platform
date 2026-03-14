from platform_core.config import get_settings, reset_settings_cache
def test_settings_cache_reset_restores_environment(monkeypatch) -> None:
    monkeypatch.setenv("APP_NAME","First Name"); reset_settings_cache(); assert get_settings().app_name == "First Name"; monkeypatch.setenv("APP_NAME","Second Name"); assert get_settings().app_name == "First Name"; reset_settings_cache(); assert get_settings().app_name == "Second Name"
