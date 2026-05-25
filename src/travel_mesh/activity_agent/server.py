from fastapi import FastAPI
from travel_mesh.common.models import AgentMessage
from travel_mesh.common.tracing import configure_tracing
from .agent_card import get_agent_card
from .executor import AgentExecutor

app = FastAPI(title="Activity Agent Real API A2A Server")
configure_tracing(app, "activity-agent")
executor = AgentExecutor()

@app.get("/.well-known/agent.json")
async def agent_card():
    return get_agent_card().model_dump()

@app.post("/message/send")
async def message_send(message: AgentMessage):
    return await executor.execute(message)

@app.get("/health")
async def health():
    return {"status": "up", "agent": "activity_agent"}
