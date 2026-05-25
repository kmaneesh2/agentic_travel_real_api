import httpx
from .models import AgentMessage, AgentResponse

class A2AClient:
    def __init__(self, base_url: str, timeout: float = 45.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def resolve_card(self) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            res = await client.get(f"{self.base_url}/.well-known/agent.json")
            res.raise_for_status()
            return res.json()

    async def send_message(self, message: AgentMessage) -> AgentResponse:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            res = await client.post(f"{self.base_url}/message/send", json=message.model_dump())
            res.raise_for_status()
            return AgentResponse.model_validate(res.json())
