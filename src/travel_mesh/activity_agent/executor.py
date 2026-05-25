from travel_mesh.common.models import AgentMessage, AgentResponse, TripRequest
from travel_mesh.mcp_clients.geo import GeoClient
from travel_mesh.mcp_clients.weather import WeatherClient
from travel_mesh.mcp_clients.activities_real import RealActivityClient

class AgentExecutor:
    async def execute(self, message: AgentMessage) -> AgentResponse:
        try:
            trip = TripRequest.model_validate(message.metadata.get("trip_request", {}))
            geo = await GeoClient().geocode(trip.destination)
            activities = await RealActivityClient().search(geo["latitude"], geo["longitude"], trip.interests)
            weather = await WeatherClient().forecast(geo["latitude"], geo["longitude"], days=5)
            return AgentResponse(agent="activity-agent", status="ok", data={"destination_geo": geo, **activities, "weather": weather})
        except Exception as exc:
            return AgentResponse(agent="activity-agent", status="error", data={"error": str(exc)})
