import sys
from mcp import ClientSession, StdioServerParameters

async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])