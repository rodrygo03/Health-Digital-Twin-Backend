# main.py
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

from schemas import AgentRequest, AgentResponse
from agent  import Agent
from session import SessionManager

session_manager = SessionManager()
agent = Agent(session_manager)

@asynccontextmanager
async def lifespan(app):
    await session_manager.connect()
    yield
    await session_manager.disconnect()

app = FastAPI(title="Health Agent", lifespan=lifespan)

@app.post("/chat", response_model=AgentResponse)
async def chat(req: AgentRequest) -> AgentResponse:
    try:
        return await agent.run(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health(): return {"status": "ok"}