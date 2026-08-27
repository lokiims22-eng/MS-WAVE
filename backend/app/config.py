from functools import lru_cache
from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore', case_sensitive=False)
    app_name: str = 'MS WAVE'
    app_version: str = '3.0.0'
    environment: Literal['development','testing','production'] = 'development'
    created_by: str = 'Mrinmoy Saikia'
    ms_wave_user: str = 'Msaikia'
    ms_wave_password_hash: str = ''
    session_secret: str = ''
    session_cookie_name: str = 'ms_wave_session'
    session_max_age_seconds: int = 28800
    cookie_secure: bool = False
    cookie_samesite: Literal['lax','strict','none'] = 'lax'
    allowed_origins: list[str] = Field(default_factory=list)
    login_rate_limit_attempts: int = 5
    login_rate_limit_window_seconds: int = 300
    provider_timeout_seconds: float = 6.0
    search_result_limit: int = 20
    searxng_url: str = ''
    brave_search_api_key: str = ''
    youtube_api_key: str = ''
    nasa_api_key: str = 'DEMO_KEY'
    github_token: str = ''
    openai_api_key: str = ''
    openai_base_url: str = 'https://api.openai.com/v1'
    openai_model: str = 'gpt-4o-mini'
    nominatim_url: str = 'https://nominatim.openstreetmap.org'
    redis_url: str = ''

    def validate_production(self):
        if self.environment == 'production':
            if len(self.session_secret) < 32:
                raise ValueError('SESSION_SECRET must be at least 32 characters.')
            if not self.ms_wave_password_hash:
                raise ValueError('MS_WAVE_PASSWORD_HASH is required.')
            if not self.cookie_secure:
                raise ValueError('COOKIE_SECURE must be true in production.')

@lru_cache
def get_settings() -> Settings:
    value = Settings()
    value.validate_production()
    return value

settings = get_settings()
