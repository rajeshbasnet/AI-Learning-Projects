import asyncio
import sys
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp_types import ListToolsResult

from order_investigation_deck.app.agent import ask_model

SERVER = Path(__file__).parent / "mcp_server.py"  # adjust the filename


def mcp_tools_to_ollama(tools: ListToolsResult) -> list[dict[str, Any]]:
    ollama_tools = []
    for tool in tools.tools:
        ollama_tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema
            }
        })

    return ollama_tools

async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            # for t in tools.tools:
            #     print(f"🔧 {t.name}")
            #     print(f"   {t.description or '(no description)'}")
            #     print(f"   {t.input_schema}")
            #     print("\n============================================================\n\n")
            #
            # result = await session.call_tool(name="get_order", arguments={"order_id": "O-218"})
            # print(json.loads(result.content[0].text))

            # Convert mcp tools to Ollama supporting tools
            ollama_tools = mcp_tools_to_ollama(tools)
            questions: list[str] = [
                "O-218 says delivered but I only got the stand. Where's the desk?",
                "I ordered 4 chairs in O-305 and only 2 came"
                "What's happening with O-412?",
                "I'm customer C-77. Where's the lamp I ordered last week?",
                "I only got one speaker stand from O-461."
                "Where is O-999?",
                "Cancel order O-218.",
            ]
            for question in questions:
                print(f"Question: {question}", file=sys.stderr)
                result = await ask_model(question=question, session=session, tools=ollama_tools)
                print(f"Answer: {result}\n")


asyncio.run(main())
