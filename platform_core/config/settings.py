from __future__ import annotations
from functools import lru_cache
from typing import Literal
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from platform_core.shared import ConfigurationError, Environment
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', case_sensitive=False, extra='ignore')
    app_name: str = Field(default='Elite Trading Platform', alias='APP_NAME')
    app_env: Environment = Field(default=Environment.DEVELOPMENT, alias='APP_ENV')
    api_v1_prefix: str = Field(default='/api/v1', alias='API_V1_PREFIX')
    debug: bool = Field(default=False, alias='DEBUG')
    log_level: Literal['DEBUG','INFO','WARNING','ERROR','CRITICAL'] = Field(default='INFO', alias='LOG_LEVEL')
    database_url: str = Field(alias='DATABASE_URL')
    jwt_secret_key: SecretStr = Field(alias='JWT_SECRET_KEY')
    jwt_algorithm: str = Field(default='HS256', alias='JWT_ALGORITHM')
    access_token_expire_minutes: int = Field(default=30, alias='ACCESS_TOKEN_EXPIRE_MINUTES')
    docs_enabled: bool = Field(default=True, alias='DOCS_ENABLED')
    strict_audit_mode: bool = Field(default=True, alias='STRICT_AUDIT_MODE')
    @model_validator(mode='after')
    def validate_safety(self):
        if self.api_v1_prefix and not self.api_v1_prefix.startswith('/'):
            raise ConfigurationError("API_V1_PREFIX must start with '/'.")
        if self.access_token_expire_minutes <= 0:
            raise ConfigurationError('ACCESS_TOKEN_EXPIRE_MINUTES must be positive.')
        if self.app_env in {Environment.STAGING, Environment.PRODUCTION} and self.jwt_secret_key.get_secret_value() in {'', 'replace_me_with_a_real_secret'}:
            raise ConfigurationError('JWT secret is missing or unsafe for non-development use.')
        return self
@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
def reset_settings_cache() -> None:
    get_settings.cache_clear()
