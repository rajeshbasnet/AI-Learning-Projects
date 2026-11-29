from datetime import datetime

from pydantic import BaseModel

class Content(BaseModel):
    line_id: str
    qty: int

class Parcel(BaseModel):
    parcel_id: str
    order_id: str
    carrier: str
    tracking_no:str
    warehouse:str
    created_at:datetime
    contents: list[Content]