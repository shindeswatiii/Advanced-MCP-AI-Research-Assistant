
from pathlib import Path

from langchain.mcp import MCPAdapter
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from dotenv import load_dotenv

import os

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

model = ChatGroq(
    model=MODEL_NAME,
    temperature=0
)


def get_mcp_config():

    return {
        "mcpServers": {
            "research": {
                "command": os.sys.executable,
                "args": [
                    str(ROOT / "mcp_servers" / "research_servers.py")
                ]
            },
            "knowledge": {
                "command": os.sys.executable,
                "args": [
                    str(ROOT / "mcp_servers" / "knowledge_server.py")
                ]
            }
        }
    }


async def run_agent(question: str):

    async with MCPAdapter(get_mcp_config()) as adapter:

        # Discover available tools from MCP servers
        tools = await adapter.list_tools()

        print("Discovered MCP tools:")

        for tool in tools:
            print(tool.name)

        # LangChain create_agent uses LangGraph
        agent = create_agent(
            model=model,
            tools=tools,
            system_prompt="""
            You are an intelligent research assistant.

            Rules:
            1. Use the knowledge tool for company document questions.
            2. Use the calculator for mathematical questions.
            3. Use database tools when saving or retrieving research.
            4. Never invent document facts.
            5. Clearly explain your results.
            """
        )

        response = await agent.ainvoke({
            "messages": [
                {"role": "user", "content": question}
            ]
        })

        return response["messages"][-1].content
