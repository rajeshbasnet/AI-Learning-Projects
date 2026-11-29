from pydantic import BaseModel


class Line(BaseModel):
    line_id: str
    sku: str
    name: str
    qty: int
    unit_price: float