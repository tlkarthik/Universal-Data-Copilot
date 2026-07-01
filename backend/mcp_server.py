"""
Model Context Protocol (MCP) Server for Universal Data Copilot

Exposes query functionality as MCP tools for integration with Claude Desktop
and other MCP clients.

Usage:
    Add to Claude Desktop config.json:
    {
      "mcpServers": {
        "data-copilot": {
          "command": "python",
          "args": ["E:\\Universal-Data-Copilot\\run_mcp_server.py"]
        }
      }
    }
"""

import asyncio
import json
import sys
import os
from pathlib import Path
from typing import Any, Dict

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("ERROR: mcp package not installed. Install with: pip install mcp", file=sys.stderr)
    sys.exit(1)

from app.agents.workflow_v2 import process_query_v2
from app.services.snowflake_service import snowflake_service

# Initialize MCP server
server = Server("universal-data-copilot")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools"""
    return [
        Tool(
            name="query",
            description="Execute a natural language query against procurement database and return results",
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "Natural language question about procurement data (e.g., 'Show top 10 suppliers by region')"
                    }
                },
                "required": ["question"]
            }
        ),
        Tool(
            name="get_schema",
            description="Get database schema information for procurement tables",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Optional: specific table name (e.g., 'supplier_master'). If omitted, returns all tables"
                    }
                }
            }
        ),
        Tool(
            name="explain_query",
            description="Explain the SQL and intent behind a natural language query without executing it",
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "Natural language question to explain"
                    }
                },
                "required": ["question"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> list[TextContent]:
    """Handle MCP tool calls"""

    if name == "query":
        question = arguments.get("question")
        result = await process_query_v2(question)

        return [TextContent(
            type="text",
            text=json.dumps({
                "question": question,
                "sql": result.get("sql"),
                "results": result.get("results", [])[:10],  # Limit to 10 for readability
                "row_count": len(result.get("results", [])),
                "execution_time_ms": result.get("execution_time_ms"),
                "explanation": result.get("explanation")
            }, indent=2, default=str)
        )]

    elif name == "get_schema":
        table_name = arguments.get("table_name")

        try:
            cursor = snowflake_service.get_cursor()

            if table_name:
                cursor.execute(f"DESCRIBE TABLE {table_name}")
                schema = cursor.fetchall()
                result = {"table": table_name, "columns": schema}
            else:
                cursor.execute("SHOW TABLES")
                tables = cursor.fetchall()
                result = {"tables": [t[1] for t in tables]}

            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=json.dumps({"error": str(e)}, indent=2)
            )]

    elif name == "explain_query":
        question = arguments.get("question")

        # Run query without execution to get intent and SQL
        result = await process_query_v2(question)

        return [TextContent(
            type="text",
            text=json.dumps({
                "question": question,
                "intent": result.get("intent"),
                "sql": result.get("sql"),
                "explanation": result.get("explanation")
            }, indent=2, default=str)
        )]

    raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
