
from fastmcp import FastMCP
from datetime import datetime
import sqlite3
from pathlib import Path

mcp = FastMCP("Research-MCP-Server")

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "research.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS research_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    return conn


@mcp.tool()
def calculate(expression: str) -> str:
    """Safely calculate a basic mathematical expression."""

    import ast
    import operator

    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod
    }

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value

        if isinstance(node, ast.BinOp):
            op = operators.get(type(node.op))
            if op is None:
                raise ValueError("Unsupported operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent too large")

            return op(left, right)

        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.USub):
                return -evaluate(node.operand)
            if isinstance(node.op, ast.UAdd):
                return evaluate(node.operand)

        raise ValueError("Invalid mathematical expression")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree)

        if abs(result) > 1e100:
            return "Result exceeds allowed limit."

        return str(result)

    except Exception as error:
        return f"Calculation error: {error}"


@mcp.tool()
def analyze_text(text: str) -> dict:
    """Analyze text and return basic statistics."""

    words = text.split()

    return {
        "word_count": len(words),
        "character_count": len(text),
        "sentence_count": len([
            sentence for sentence in text.split(".")
            if sentence.strip()
        ])
    }


@mcp.tool()
def save_research(topic: str, result: str) -> str:
    """Save a research result into SQLite."""

    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO research_history
            (topic, result, created_at)
            VALUES (?, ?, ?)
            """,
            (topic, result, datetime.now().isoformat())
        )

        conn.commit()
        return "Research saved successfully."

    finally:
        conn.close()


@mcp.tool()
def get_research_history(limit: int = 10) -> list:
    """Retrieve previously saved research records."""

    if not 1 <= limit <= 100:
        return [{"error": "Limit must be between 1 and 100"}]

    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT id, topic, result, created_at
            FROM research_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [
            {
                "id": row[0],
                "topic": row[1],
                "result": row[2],
                "created_at": row[3]
            }
            for row in rows
        ]

    finally:
        conn.close()


@mcp.resource("research://server-info")
def server_info() -> str:
    """Information about the research MCP server."""

    return "Research server provides calculations, text analysis and SQLite storage."


@mcp.prompt()
def research_prompt(topic: str) -> str:
    """Create a structured research prompt."""

    return f"""
    Research topic: {topic}

    Provide:
    1. Introduction
    2. Important findings
    3. Supporting evidence
    4. Conclusion
    5. Limitations
    """


if __name__ == "__main__":
    mcp.run(transport="stdio")

