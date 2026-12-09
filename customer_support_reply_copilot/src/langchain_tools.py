"""
LangChain tools over the customer-support search service.

- Happy path only: failures are raised and handled by `handle_tool_errors`.
- response_format="content_and_artifact":
    content  -> JSON string the LLM reads
    artifact -> list[CustomerSupport] for application code (ToolMessage.artifact),
                never sent to the LLM.
- An empty result is a normal, successful result, not an error.
"""
import json

from langchain.tools import tool
from pydantic import BaseModel, Field

from customer_support_reply_copilot.src.models.customer_support import CustomerSupport
from customer_support_reply_copilot.src.retriever import (
    search_customer_support_examples, get_support_examples_by_id)
from customer_support_reply_copilot.src.tool_errors import ToolInputError, ToolUnavailableError


class CustomerSupportQueryInput(BaseModel):
    query: str = Field(
        description=("The customer's query, or a short paraphrase of their problem. "
                     "Example: 'I want to cancel the order I placed yesterday'."))

    intent: str = Field(
        description=("The intent label of the customer's message, in snake_case. "
                     "Examples: 'cancel_order', 'track_order', 'get_refund', 'change_order', 'check_invoice'."))


class CustomerSupportDocumentId(BaseModel):
    doc_id: str = Field(
        description=("ID of a support document stored in Search, e.g. 'CSR-34427'."))


@tool("Search",
      args_schema=CustomerSupportQueryInput,
      response_format="content_and_artifact")
def search_support_examples(query: str, intent: str) -> tuple[str, list[CustomerSupport]]:
    """Search past customer-support conversations similar to the customer's message.

    Use this FIRST when drafting a reply, to find how similar requests with the same
    intent were answered before. Returns a JSON list of past examples (each with an ID,
    the customer's message, and the agent's reply). An empty result means no similar
    examples exist; then draft the reply from standard support policy."""

    query, intent = query.strip(), intent.strip().lower()

    if not query or not intent:
        raise ToolInputError("'query' and 'intent' must both be non-empty strings")

    try:
        results = search_customer_support_examples(query, intent)
        if results:
            return (_content_to_json(results.docs), results.docs)
        else:
            return (f"No past support examples found for intent '{intent}'. "
                    "Draft the reply without examples, following standard support policy.", [])
    except RuntimeError as e:
        raise ToolUnavailableError(str(e))


@tool("Search by ID",
      args_schema=CustomerSupportDocumentId,
      response_format="content_and_artifact")
def get_support_eg_by_id(doc_id: str) -> tuple[str, list[CustomerSupport]]:
    """Fetch one past support example by its exact document ID (e.g. 'CSR-34427').

    Use this only when you already have a specific ID, for example one returned by
    search_support_examples or mentioned by the user. Do not guess IDs."""

    doc_id = doc_id.strip()

    if not doc_id:
        raise ToolInputError("'doc_id' must be a non-empty string")

    try:
        results = get_support_examples_by_id(doc_id)
        if results:
            return (_content_to_json(results.docs), results.docs)
        else:
            return (f"No support example exists with ID '{doc_id}'.", [])
    except RuntimeError as e:
        raise ToolUnavailableError(str(e))


def _content_to_json(docs: list[CustomerSupport]) -> str:
    return json.dumps([doc.model_dump(mode="json") for doc in docs], ensure_ascii=False)


SUPPORT_TOOLS = [search_support_examples, get_support_eg_by_id]
