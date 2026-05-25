from fastapi import FastAPI
from travel_mesh.common.models import TripRequest
from travel_mesh.common.tracing import configure_tracing
from .orchestrator import TripOrchestrator

app = FastAPI(title="Host Agent Orchestrator")
configure_tracing(app, "host-agent")
orchestrator = TripOrchestrator()

@app.post("/plan-trip")
async def plan_trip(req: TripRequest):
    return await orchestrator.plan_trip(req)

@app.get("/health")
async def health():
    return {"status": "up", "agent": "host-agent"}
