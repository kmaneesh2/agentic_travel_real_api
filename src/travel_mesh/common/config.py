from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    adk_model: str = "gemini-2.5-flash"
    google_api_key: str | None = None
    host_agent_url: str = "http://localhost:10000"
    airline_agent_url: str = "http://localhost:10001"
    hotel_agent_url: str = "http://localhost:10002"
    activity_agent_url: str = "http://localhost:10003"
    duffel_access_token: str | None = None
    duffel_base_url: str = "https://api.duffel.com"
    duffel_api_version: str = "v2"
    geoapify_api_key: str | None = None
    opentripmap_api_key: str | None = None
    open_meteo_geocoding_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    open_meteo_forecast_url: str = "https://api.open-meteo.com/v1/forecast"
    overpass_url: str = "https://overpass-api.de/api/interpreter"
    wikipedia_api_url: str = "https://en.wikipedia.org/w/api.php"
    wikipedia_rest_url: str = "https://en.wikipedia.org/api/rest_v1/page/summary"
    enable_otel: bool = False
    otel_service_name: str = "agentic-travel-mesh-real-api"
    otel_exporter_otlp_endpoint: str = "http://localhost:14318"

@lru_cache
def get_settings() -> Settings:
    return Settings()
