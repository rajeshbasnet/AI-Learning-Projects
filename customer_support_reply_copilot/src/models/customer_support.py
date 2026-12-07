from enum import StrEnum
from typing import TypeVar

from pydantic import BaseModel


class Category(StrEnum):
    ACCOUNT = "ACCOUNT"
    CANCEL = "CANCEL"
    DELIVERY = "DELIVERY"
    FEEDBACK = "FEEDBACK"
    INVOICE = "INVOICE"
    NEWSLETTER = "NEWSLETTER"
    ORDER = "ORDER"
    PAYMENT = "PAYMENT"
    REFUND = "REFUND"
    SHIPPING = "SHIPPING"
    CONTACT = "CONTACT"
    SUBSCRIPTION = "SUBSCRIPTION"


class CustomerSupport(BaseModel):
    id: str
    flags: str
    instruction: str
    category: Category
    intent: str
    response: str
    embedding: list[float] | None = None


class SearchResponse(BaseModel):
    num_found: int
    docs: list[CustomerSupport]
