from typing import Any, Optional

from opensearchpy.exceptions import OpenSearchException

from order_investigation_deck.app.clients.opensearch_client import os_client
from order_investigation_deck.app.util.util import ORDER_INDEX_NAME, PARCEL_INDEX_NAME, CARRIER_EVENT_INDEX_NAME


def get_order_by_id(order_id: str) -> dict[str, Any]:
    try:
        response = os_client.get(index=ORDER_INDEX_NAME, id=order_id)
        return response["_source"] if response["found"] else {}
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}") from e


def get_parcel_by_order_id(order_id: str) -> list[dict[str, Any]]:
    try:
        response = os_client.search(
            index=PARCEL_INDEX_NAME,
            body={
                "query": {
                    "match": {
                        "order_id": order_id
                    }
                }
            }
        )
        return response["hits"]["hits"] if response["hits"]["total"]["value"] >= 1 else []
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}") from e


def get_events_by_parcel_id(parcel_id: str) -> list[dict[str, Any]]:
    try:
        tracking_no: str = _get_tracking_no_by_parcel_id(parcel_id)

        if not tracking_no:
            raise ValueError(f"Missing tracking_no for Parcel with id: {parcel_id}")

        response = os_client.search(
            index=CARRIER_EVENT_INDEX_NAME,
            body={
                "query": {
                    "match": {
                        "tracking_no": tracking_no
                    }
                }
            }
        )
        return response["hits"]["hits"] if response["hits"]["total"]["value"] >= 1 else []
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}") from e


def get_orders_by_params(customer_id: str | None, item: str | None, placed_from: str | None,
                         placed_to: str | None) -> list:
    filters = []
    must = []

    if customer_id:
        search_customer_id_by_term_query = {
            "term": {
                "customer.customer_id": f"{customer_id}"
            }
        }
        filters.append(search_customer_id_by_term_query)

    if item:
        search_item__by_nested_query = {
            "nested": {
                "path": "lines",
                "query": {
                    "match": {
                        "lines.name": "lamp"
                    }
                }
            }
        }
        must.append(search_item__by_nested_query)

    if placed_from or placed_to:
        range_dt = {}
        if placed_from: range_dt["gte"] = placed_from
        if placed_to: range_dt["lte"] = placed_to

        range_query = {
            "range": {
                "placed_at": range_dt
            }
        }
        filters.append(range_query)

    query = {
        "size": 10,
        "query": {
            "bool": {
                "filter": filters,
                "must": must
            }
        },
        "sort": {"placed_at": {"order": "desc"}}
    }

    try:
        response = os_client.search(body=query, index=ORDER_INDEX_NAME)
        return response["hits"]["hits"]
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}") from e


def _get_tracking_no_by_parcel_id(parcel_id: str) -> str:
    try:
        response = os_client.get(index=PARCEL_INDEX_NAME, id=parcel_id)
        return response["_source"]["tracking_no"] if response["found"] else ""
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}") from e


if __name__ == "__main__":
    print(get_orders_by_params("C-77", "lamp", "2026-11-16", "2026-11-22"))
