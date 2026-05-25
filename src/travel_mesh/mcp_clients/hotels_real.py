import httpx
from travel_mesh.common.config import get_settings

class RealHotelClient:
    async def search(self, latitude: float, longitude: float, radius_m: int = 5000, limit: int = 10) -> dict:
        settings = get_settings()
        if settings.geoapify_api_key:
            return await self._geoapify(latitude, longitude, radius_m, limit, settings.geoapify_api_key)
        return await self._overpass(latitude, longitude, radius_m, limit)

    async def _geoapify(self, lat: float, lon: float, radius_m: int, limit: int, api_key: str) -> dict:
        params = {"categories": "accommodation.hotel,accommodation.motel,accommodation.apartment", "filter": f"circle:{lon},{lat},{radius_m}", "bias": f"proximity:{lon},{lat}", "limit": limit, "apiKey": api_key}
        async with httpx.AsyncClient(timeout=30) as client:
            res = await client.get("https://api.geoapify.com/v2/places", params=params)
            res.raise_for_status(); data = res.json()
        hotels = []
        for f in data.get("features", []):
            props = f.get("properties", {})
            hotels.append({"name": props.get("name") or "Unnamed accommodation", "address": props.get("formatted"), "distance_m": props.get("distance"), "categories": props.get("categories", []), "source_id": props.get("place_id")})
        return {"source": "Geoapify Places API", "hotels": hotels}

    async def _overpass(self, lat: float, lon: float, radius_m: int, limit: int) -> dict:
        query = f"""[out:json][timeout:25];(node["tourism"="hotel"](around:{radius_m},{lat},{lon});node["tourism"="motel"](around:{radius_m},{lat},{lon});node["tourism"="guest_house"](around:{radius_m},{lat},{lon});way["tourism"="hotel"](around:{radius_m},{lat},{lon});way["tourism"="motel"](around:{radius_m},{lat},{lon});way["tourism"="guest_house"](around:{radius_m},{lat},{lon}););out center tags {limit};"""
        settings = get_settings()
        async with httpx.AsyncClient(timeout=45) as client:
            res = await client.post(settings.overpass_url, data={"data": query})
            res.raise_for_status(); data = res.json()
        hotels = []
        for el in data.get("elements", [])[:limit]:
            tags = el.get("tags", {}); center = el.get("center", {})
            hotels.append({"name": tags.get("name") or "Unnamed accommodation", "type": tags.get("tourism"), "address": ", ".join(v for k, v in tags.items() if k.startswith("addr:") and isinstance(v, str)) or None, "latitude": el.get("lat") or center.get("lat"), "longitude": el.get("lon") or center.get("lon"), "website": tags.get("website"), "source_id": el.get("id")})
        return {"source": "OpenStreetMap Overpass API", "hotels": hotels}
