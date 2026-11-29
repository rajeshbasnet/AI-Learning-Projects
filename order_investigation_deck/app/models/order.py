from pydantic import BaseModel
from datetime import date, datetime

from customer import Customer
from line import Line


class Order(BaseModel):
    order_id: str
    customer: Customer
    placed_at: datetime
    status: str
    lines: list[Line]
