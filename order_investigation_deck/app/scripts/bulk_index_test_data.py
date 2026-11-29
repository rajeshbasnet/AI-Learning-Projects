import json

from pathlib import Path
from typing import Any

from order_investigation_deck.app.clients.opensearch_client import os_client
from order_investigation_deck.app.util.util import INDICES_NAME
from order_investigation_deck.app.models.order import Order
from order_investigation_deck.app.models.parcel import Parcel
from order_investigation_deck.app.models.carrier_event import CarrierEvent

PARENT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PARENT_DIR / "data"


def load_filler_data() -> None:
    data_files = [DATA_DIR / "filler.json", DATA_DIR / "scenario.json"]
    orders: list[Order] = []
    parcels: list[Parcel] = []
    carrier_events: list[CarrierEvent] = []

    for file in data_files:
        with open(file, "r", encoding="utf-8") as data_file:
            data_json = json.load(data_file)
            orders.extend(data_json["orders"])
            parcels.extend(data_json["parcels"])
            carrier_events.extend(data_json["carrier_events"])


def bulk_index_filler_data() -> None:
    pass # todo
