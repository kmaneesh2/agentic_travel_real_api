from travel_mesh.common.models import AgentMessage, AgentResponse, TripRequest
from travel_mesh.mcp_clients.geo import GeoClient
from travel_mesh.mcp_clients.hotels_real import RealHotelClient

class AgentExecutor:
    async def execute(self, message: AgentMessage) -> AgentResponse:
        try:
            trip = TripRequest.model_validate(message.metadata.get("trip_request", {}))
            geo = await GeoClient().geocode(trip.destination)
            result = await RealHotelClient().search(geo["latitude"], geo["longitude"])
            result["destination_geo"] = geo
            return AgentResponse(agent="hotel-agent", status="ok", data=result)
        except Exception as exc:
            return AgentResponse(agent="hotel-agent", status="error", data={"error": str(exc)})
