import asyncio, uuid
from travel_mesh.common.a2a_client import A2AClient
from travel_mesh.common.config import get_settings
from travel_mesh.common.models import AgentMessage, TripRequest

class TripOrchestrator:
    def __init__(self):
        s = get_settings()
        self.remote_agents = {"airline": A2AClient(s.airline_agent_url), "hotel": A2AClient(s.hotel_agent_url), "activity": A2AClient(s.activity_agent_url)}

    async def plan_trip(self, trip: TripRequest) -> dict:
        msg = AgentMessage(id=str(uuid.uuid4()), role="user", text=f"Plan trip from {trip.origin} to {trip.destination}", metadata={"trip_request": trip.model_dump()})
        responses = await asyncio.gather(*(c.send_message(msg) for c in self.remote_agents.values()), return_exceptions=True)
        result = {"request": trip.model_dump(), "agents": {}, "warnings": [], "summary": []}
        for name, response in zip(self.remote_agents.keys(), responses):
            if isinstance(response, Exception):
                result["agents"][name] = {"status": "error", "error": str(response)}
                result["warnings"].append(f"{name} agent failed: {response}")
            else:
                result["agents"][name] = response.model_dump()
                result["warnings"].extend(response.warnings)
        flights = result["agents"].get("airline", {}).get("data", {}).get("offers", [])
        hotels = result["agents"].get("hotel", {}).get("data", {}).get("hotels", [])
        activities = result["agents"].get("activity", {}).get("data", {}).get("activities", [])
        result["summary"] = [f"Flights returned: {len(flights)} real Duffel offers" if flights else "No real flight offers returned; check DUFFEL_ACCESS_TOKEN and IATA codes.", f"Hotels returned: {len(hotels)} real accommodation records", f"Activities returned: {len(activities)} real attraction records"]
        return result
