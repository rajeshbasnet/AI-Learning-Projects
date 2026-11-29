from pydantic import BaseModel
from datetime import date, datetime

from order_investigation_deck.app.models.customer import Customer
from order_investigation_deck.app.models.line import Line


class Order(BaseModel):
    order_id: str
    customer: Customer
    placed_at: datetime
    status: str
    lines: list[Line]
