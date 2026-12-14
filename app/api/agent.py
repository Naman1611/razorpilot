
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.agents.graph import chat_with_razorpilot

router = APIRouter(
    prefix="/api/v1/agent",
    tags=["AI Agent"],
)


class AgentChatRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000
    )


class AgentChatResponse(BaseModel):
    answer: str


@router.post("/chat", response_model=AgentChatResponse)
def chat_with_agent(request: AgentChatRequest):
    try:
        answer = chat_with_razorpilot(request.question)

        return AgentChatResponse(answer=answer)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AI investigation failed. Please try again."
        )
