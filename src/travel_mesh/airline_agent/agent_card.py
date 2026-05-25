from travel_mesh.common.config import get_settings
from travel_mesh.common.models import AgentCard

def get_agent_card() -> AgentCard:
    settings = get_settings()
    url = settings.airline_agent_url
    return AgentCard(name="airline-agent", description="Searches real flight offers using Duffel Flights API", url=url, skills=[{"id": "search_flights", "name": "search_flights", "description": "Searches real flight offers using Duffel Flights API"}])
