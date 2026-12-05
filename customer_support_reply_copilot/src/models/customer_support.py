from enum import Enum
from pydantic import BaseModel


class Category(Enum):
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
