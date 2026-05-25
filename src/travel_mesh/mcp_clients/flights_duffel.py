import httpx
from travel_mesh.common.config import get_settings

class DuffelFlightClient:
    IATA = {"phoenix": "PHX", "london": "LHR", "new york": "JFK", "los angeles": "LAX", "san francisco": "SFO", "chicago": "ORD", "dallas": "DFW", "miami": "MIA", "paris": "CDG", "tokyo": "HND", "delhi": "DEL", "mumbai": "BOM", "toronto": "YYZ", "seattle": "SEA", "atlanta": "ATL", "boston": "BOS"}
    def _iata(self, value: str) -> str:
        clean = value.strip()
        return clean.upper() if len(clean) == 3 and clean.isalpha() else self.IATA.get(clean.lower(), clean.upper())

    async def search(self, origin: str, destination: str, departure_date: str, return_date: str | None, adults: int = 1) -> dict:
        settings = get_settings()
        if not settings.duffel_access_token:
            return {"status": "setup_required", "source": "Duffel Flights API", "message": "Set DUFFEL_ACCESS_TOKEN in .env to retrieve real flight offers.", "offers": []}
        slices = [{"origin": self._iata(origin), "destination": self._iata(destination), "departure_date": departure_date}]
        if return_date:
            slices.append({"origin": self._iata(destination), "destination": self._iata(origin), "departure_date": return_date})
        payload = {"data": {"slices": slices, "passengers": [{"type": "adult"} for _ in range(max(adults, 1))], "cabin_class": "economy"}}
        headers = {"Authorization": f"Bearer {settings.duffel_access_token}", "Duffel-Version": settings.duffel_api_version, "Content-Type": "application/json", "Accept": "application/json"}
        url = f"{settings.duffel_base_url.rstrip('/')}/air/offer_requests?return_offers=true"
        async with httpx.AsyncClient(timeout=60) as client:
            res = await client.post(url, json=payload, headers=headers)
            if res.status_code >= 400:
                return {"status": "api_error", "source": "Duffel Flights API", "message": res.text[:1000], "offers": []}
            data = res.json().get("data", {})
        offers = []
        for offer in (data.get("offers") or [])[:5]:
            offers.append({"id": offer.get("id"), "total_amount": offer.get("total_amount"), "total_currency": offer.get("total_currency"), "owner": (offer.get("owner") or {}).get("name"), "expires_at": offer.get("expires_at"), "slices": [{"origin": s.get("origin", {}).get("iata_code"), "destination": s.get("destination", {}).get("iata_code"), "duration": s.get("duration"), "segments": [{"airline": (seg.get("operating_carrier") or seg.get("marketing_carrier") or {}).get("name"), "flight_number": seg.get("marketing_carrier_flight_number"), "departing_at": seg.get("departing_at"), "arriving_at": seg.get("arriving_at")} for seg in s.get("segments", [])]} for s in offer.get("slices", [])]})
        return {"status": "ok", "source": "Duffel Flights API", "offers": offers}
