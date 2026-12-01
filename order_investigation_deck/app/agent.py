import json
import sys

from mcp import ClientSession
from pydantic import BaseModel
from typing import Optional, Any
from ollama import chat
from ollama._types import RequestError, ResponseError

from order_investigation_deck.app.util.system_prompt import SYSTEM


class ChatMessage(BaseModel):
    role: str
    content: str
    tool_name: Optional[str | None] = None


class MessageRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    think: bool = False
    stream: bool = False
    format: Optional[dict[str, Any]] = None
    tools: list[dict]


async def ask_model(question: str, session: ClientSession, tools: list[dict]) -> str:
    message_request = MessageRequest(
        model="qwen3.5:4b",
        messages=[ChatMessage(role="system", content=SYSTEM), ChatMessage(role="user", content=question)],
        tools=tools
    )

    print(f"Question: {question}", file=sys.stderr)

    for round_no in range(0, 6):
        try:
            res = chat(**message_request.model_dump())
            message = res.json()

            if type(message) is str:
                message = json.loads(message)

            message_request.messages.append(
                ChatMessage(
                    role=message["message"]["role"],
                    content=message["message"]["content"]
                )
            )

            calls = message["message"]["tool_calls"]
            if not calls:
                return message["message"]["content"]
            else:
                print(f"Needs tool calling......", file=sys.stderr)
                for index, call in enumerate(calls, start=1):
                    tool_name = call["function"]["name"]
                    args = call["function"]["arguments"]
                    print(f"{index} -- Tool call: {tool_name} Args: {args}", file=sys.stderr)
                    result = await session.call_tool(name=tool_name, arguments=args)
                    parsed_result = result.model_dump()["content"][0]["text"]
                    message_request.messages.append(ChatMessage(
                        role="tool",
                        content=parsed_result,
                        tool_name=tool_name
                    ))
        except (RequestError, ResponseError) as e:
            print(f"ERROR: {e}")
    return "I could not finish looking this up even with 6 rounds."
