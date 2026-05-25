import httpx
from travel_mesh.common.config import get_settings

class GeoClient:
    async def geocode(self, city: str) -> dict:
        settings = get_settings()
        params = {"name": city, "count": 1, "language": "en", "format": "json"}
        async with httpx.AsyncClient(timeout=20) as client:
            res = await client.get(settings.open_meteo_geocoding_url, params=params)
            res.raise_for_status()
            data = res.json()
        results = data.get("results") or []
        if not results:
            raise ValueError(f"Could not geocode city: {city}")
        item = results[0]
        return {"name": item.get("name"), "country": item.get("country"), "latitude": item["latitude"], "longitude": item["longitude"], "timezone": item.get("timezone"), "source": "Open-Meteo Geocoding API"}
