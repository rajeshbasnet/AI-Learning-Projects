import json

from pathlib import Path
from typing import Any

from opensearchpy.exceptions import OpenSearchException

from order_investigation_deck.app.clients.opensearch_client import os_client
from order_investigation_deck.app.util.util import ORDER_INDEX_NAME, PARCEL_INDEX_NAME, CARRIER_EVENT_INDEX_NAME
from order_investigation_deck.app.models.order import Order
from order_investigation_deck.app.models.parcel import Parcel
from order_investigation_deck.app.models.carrier_event import CarrierEvent

PARENT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PARENT_DIR / "data"


def bulk_index_filler_data() -> None:
    orders: list[Order] = []
    parcels: list[Parcel] = []
    carrier_events: list[CarrierEvent] = []

    _load_filler_data(orders, parcels, carrier_events)

    # Build bulk indexing data from all entities
    operations = []
    operations.extend(_build_orders_indexing_bulk(orders))
    operations.extend(_build_parcels_indexing_bulk(parcels))
    operations.extend(_build_carrier_events_indexing_bulk(carrier_events))

    try:
        response = os_client.bulk(body=operations)

        if response["errors"]:
            response_items: list[dict[str, Any]] = [item for item in response["items"] if
                                                    item["index"]["_index"]["error"]]
            print(f"Bulk indexing failed for [{len(response_items)}/{len(operations)}] documents.")
            for item in response_items:
                print(f"ERROR: {item}")
        else:
            print("Bulk indexed filler records.")
    except OpenSearchException as e:
        raise RuntimeError(f"[OpenSearch Exception]. Error: {e}") from e


def _load_filler_data(orders: list[Order], parcels: list[Parcel],
                      carrier_events: list[CarrierEvent]) -> None:
    data_files = [DATA_DIR / "filler.json", DATA_DIR / "scenario.json"]

    for file in data_files:
        with open(file, "r", encoding="utf-8") as data_file:
            data_json = json.load(data_file)
            orders.extend(Order.model_validate(order) for order in data_json["orders"])
            parcels.extend(Parcel.model_validate(parcel) for parcel in data_json["parcels"])
            carrier_events.extend(
                CarrierEvent.model_validate(carrier_event) for carrier_event in data_json["carrier_events"])


def _build_orders_indexing_bulk(orders: list[Order]) -> list:
    operations = []
    # Build bulk indexing data
    for order in orders:
        operations.append({"index": {"_index": ORDER_INDEX_NAME, "_id": order.order_id}})
        operations.append(order.model_dump_json(ensure_ascii=False))

    return operations


def _build_parcels_indexing_bulk(parcels: list[Parcel]) -> list:
    operations = []
    # Build bulk indexing data
    for parcel in parcels:
        operations.append({"index": {"_index": PARCEL_INDEX_NAME, "_id": parcel.parcel_id}})
        operations.append(parcel.model_dump_json(ensure_ascii=False))

    return operations


def _build_carrier_events_indexing_bulk(carrier_events: list[CarrierEvent]) -> list:
    operations = []
    # Build bulk indexing data
    for carrier_event in carrier_events:
        operations.append({"index": {"_index": CARRIER_EVENT_INDEX_NAME, "_id": carrier_event.event_id}})
        operations.append(carrier_event.model_dump_json(ensure_ascii=False))

    return operations


if __name__ == "__main__":
    bulk_index_filler_data()
