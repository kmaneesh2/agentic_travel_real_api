from travel_mesh.common.config import get_settings
from travel_mesh.common.models import AgentCard

def get_agent_card() -> AgentCard:
    settings = get_settings()
    url = settings.activity_agent_url
    return AgentCard(name="activity-agent", description="Searches real attractions using OpenTripMap or Wikipedia GeoSearch", url=url, skills=[{"id": "search_activities", "name": "search_activities", "description": "Searches real attractions using OpenTripMap or Wikipedia GeoSearch"}])
