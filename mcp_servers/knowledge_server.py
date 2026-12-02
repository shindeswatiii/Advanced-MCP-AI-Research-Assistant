
from fastmcp import FastMCP
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rag.retriever import search_documents

mcp = FastMCP("Knowledge-MCP-Server")


@mcp.tool()
def search_knowledge(question: str) -> list:
    """Search company policy documents using RAG."""

    return search_documents(question)


@mcp.resource("knowledge://description")
def knowledge_info() -> str:
    """Describe the knowledge base."""

    return "Company knowledge base containing policy and governance documents."


@mcp.prompt()
def knowledge_prompt(question: str) -> str:
    """Create an instruction for document-based question answering."""

    return f"""
    Answer using the retrieved document information.

    Question: {question}

    If information is missing, clearly state that
    the documents do not provide the answer.

    Do not invent facts.
    """


if __name__ == "__main__":
    mcp.run(transport="stdio")
