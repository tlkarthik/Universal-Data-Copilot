"""
Launch MCP server for Universal Data Copilot
"""
import sys
import os
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))
os.chdir(backend_dir)

# Run MCP server
if __name__ == "__main__":
    from backend import mcp_server
    import asyncio
    asyncio.run(mcp_server.main())
