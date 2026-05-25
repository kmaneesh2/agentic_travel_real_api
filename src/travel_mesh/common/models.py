from pydantic import BaseModel, Field
from typing import Any

class TripRequest(BaseModel):
    origin: str
    destination: str
    departure_date: str
    return_date: str | None = None
    adults: int = 1
    budget_usd: float | None = None
    interests: list[str] = Field(default_factory=lambda: ["sightseeing", "food", "culture"])

class AgentMessage(BaseModel):
    id: str
    role: str = "user"
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)

class AgentResponse(BaseModel):
    agent: str
    status: str = "ok"
    data: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)

class AgentCard(BaseModel):
    name: str
    description: str
    url: str
    version: str = "0.2.0"
    skills: list[dict[str, Any]]
