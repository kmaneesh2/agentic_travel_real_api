import httpx
from urllib.parse import quote
from travel_mesh.common.config import get_settings

class RealActivityClient:
    async def search(self, latitude: float, longitude: float, interests: list[str], radius_m: int = 7000, limit: int = 10) -> dict:
        settings = get_settings()
        if settings.opentripmap_api_key:
            return await self._opentripmap(latitude, longitude, interests, radius_m, limit, settings.opentripmap_api_key)
        return await self._wikipedia(latitude, longitude, limit)

    async def _opentripmap(self, lat: float, lon: float, interests: list[str], radius_m: int, limit: int, api_key: str) -> dict:
        params = {"radius": radius_m, "lon": lon, "lat": lat, "kinds": ",".join(interests) if interests else "interesting_places", "rate": 2, "format": "json", "limit": limit, "apikey": api_key}
        async with httpx.AsyncClient(timeout=30) as client:
            res = await client.get("https://api.opentripmap.com/0.1/en/places/radius", params=params)
            res.raise_for_status(); items = res.json()
        activities = [{"name": i.get("name") or "Unnamed attraction", "kinds": i.get("kinds"), "distance_m": i.get("dist"), "rating": i.get("rate"), "xid": i.get("xid")} for i in items if i.get("name")]
        return {"source": "OpenTripMap API", "activities": activities[:limit]}

    async def _wikipedia(self, lat: float, lon: float, limit: int) -> dict:
        settings = get_settings()
        params = {"action": "query", "list": "geosearch", "gscoord": f"{lat}|{lon}", "gsradius": 10000, "gslimit": limit, "format": "json"}
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            res = await client.get(settings.wikipedia_api_url, params=params)
            res.raise_for_status(); hits = res.json().get("query", {}).get("geosearch", [])
            activities = []
            for hit in hits[:limit]:
                title = hit.get("title"); summary = None
                if title:
                    sr = await client.get(f"{settings.wikipedia_rest_url}/{quote(title)}")
                    if sr.status_code == 200: summary = sr.json().get("extract")
                activities.append({"name": title, "distance_m": hit.get("dist"), "latitude": hit.get("lat"), "longitude": hit.get("lon"), "summary": summary, "pageid": hit.get("pageid")})
        return {"source": "Wikipedia GeoSearch API", "activities": activities}
