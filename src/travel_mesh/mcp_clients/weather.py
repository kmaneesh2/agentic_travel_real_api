import httpx
from travel_mesh.common.config import get_settings

class WeatherClient:
    async def forecast(self, latitude: float, longitude: float, days: int = 5) -> dict:
        settings = get_settings()
        params = {"latitude": latitude, "longitude": longitude, "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max", "forecast_days": min(max(days, 1), 16), "timezone": "auto"}
        async with httpx.AsyncClient(timeout=20) as client:
            res = await client.get(settings.open_meteo_forecast_url, params=params)
            res.raise_for_status()
            return {"source": "Open-Meteo Forecast API", "forecast": res.json().get("daily", {})}
