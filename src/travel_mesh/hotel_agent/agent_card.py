from travel_mesh.common.config import get_settings
from travel_mesh.common.models import AgentCard

def get_agent_card() -> AgentCard:
    settings = get_settings()
    url = settings.hotel_agent_url
    return AgentCard(name="hotel-agent", description="Searches real accommodations using Geoapify or OpenStreetMap Overpass", url=url, skills=[{"id": "search_hotels", "name": "search_hotels", "description": "Searches real accommodations using Geoapify or OpenStreetMap Overpass"}])
