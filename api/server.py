
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.agents import run_agent

app = FastAPI(
    title="Advanced MCP AI Assistant",
    description="AI assistant using MCP, RAG and LangGraph",
    version="1.0.0"
)


class QuestionRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=5000
    )


class AnswerResponse(BaseModel):
    question: str
    answer: str


@app.get("/")
def home():
    return {
        "message": "Advanced MCP AI Assistant is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):

    try:
        answer = await run_agent(request.question)

        return AnswerResponse(
            question=request.question,
            answer=answer
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
