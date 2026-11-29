from datetime import datetime

from pydantic import BaseModel


class CarrierEvent(BaseModel):
    event_id: str
    tracking_no: str
    event_type: str
    occurred_at: datetime
    location: str
    note: str