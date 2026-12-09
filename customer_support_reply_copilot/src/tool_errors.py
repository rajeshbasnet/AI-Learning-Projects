"""
Shared error handling for every tool used by the agent.

Tools only contain the happy path and raise one of the exceptions below.
The `handle_tool_errors` middleware turns each exception into a
ToolMessage(status="error") with an instruction that fits the failure:

    ToolInputError / arg validation -> model fixes its arguments and retries
    ToolUnavailableError            -> backend down, do NOT retry
    anything else                   -> unexpected bug, do NOT retry

"No results" is not an error: tools return it as a normal result.

Usage:
    agent = create_agent(model, tools=[...], middleware=[handle_tool_errors])
"""
import logging

from typing import Callable, Awaitable

import sys
from langchain_core.tools import ToolException
from langchain_core.messages import ToolMessage
from langchain.tools.tool_node import ToolCallRequest
from langchain.agents.middleware import wrap_tool_call

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
log = logging.getLogger(__name__)


class ToolInputError(Exception):
    """The model passed invalid arguments. User can fix them and retry."""


class ToolUnavailableError(Exception):
    """A backend the tool depends on (OpenSearch, Ollama, ...) is down. Retrying won't help."""


# def _build_error_result()

def _build_tool_message_from_error_result(request: ToolCallRequest, error_message):
    return ToolMessage(
        content=error_message,
        tool_call_id=request.tool_call["id"],
        name=request.tool_call["name"],
        status="error"
    )


@wrap_tool_call
async def handle_tool_call_errors(request: ToolCallRequest,
                                  handler: Callable[[ToolCallRequest], Awaitable[ToolMessage]]):
    name = request.tool_call["name"]
    try:
        await handler(request)
    except ToolInputError as e:
        message = f"Invalid arguments for '{name}': {e}. Fix the arguments and call the tool again."
        log.exception(message)
        return _build_tool_message_from_error_result(request, message)
    except ToolUnavailableError as e:
        message = (f"'{name}' is temporarily unavailable. Do NOT call it again in this conversation; "
                   f"continue without its result.")
        log.exception(message)
        return _build_tool_message_from_error_result(request, message)
    except RuntimeError as e:
        # Never leak raw exception text (hosts, index names, stack info) to the model.
        message = f"'{name}' failed unexpectedly. Do NOT call it again; continue without its result."
        log.exception("Unexpected error in tool %s (args=%r)", name, request.tool_call.get("args"))
        return _build_tool_message_from_error_result(request, message)
