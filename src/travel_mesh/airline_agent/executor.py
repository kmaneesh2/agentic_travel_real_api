from travel_mesh.common.models import AgentMessage, AgentResponse, TripRequest
from travel_mesh.mcp_clients.flights_duffel import DuffelFlightClient

class AgentExecutor:
    async def execute(self, message: AgentMessage) -> AgentResponse:
        try:
            trip = TripRequest.model_validate(message.metadata.get("trip_request", {}))
            result = await DuffelFlightClient().search(trip.origin, trip.destination, trip.departure_date, trip.return_date, trip.adults)
            warnings = [] if result.get("status") == "ok" else [result.get("message", "Flight API did not return offers.")]
            return AgentResponse(agent="airline-agent", status=result.get("status", "ok"), data=result, warnings=warnings)
        except Exception as exc:
            return AgentResponse(agent="airline-agent", status="error", data={"error": str(exc)})
