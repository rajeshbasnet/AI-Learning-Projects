from fastapi import FastAPI

from order_investigation_deck.app.services.service import get_order_by_id, get_parcel_by_order_id, \
    get_events_by_parcel_id, get_orders_by_params

from order_investigation_deck.app.scripts.create_index_script import create_indices
from order_investigation_deck.app.scripts.bulk_index_test_data import bulk_index_filler_data

# Apply mappings, create indices,  and aliases
create_indices()

# Index filler data into respective index
bulk_index_filler_data()

app = FastAPI()

@app.get("/orders/search")
def get_orders(customer_id: str | None, item: str | None, placed_from: str | None, placed_to: str | None):
    orders:list = get_orders_by_params(customer_id, item, placed_from, placed_to)
    return {
        "content": orders,
        "found": len(orders),
        "isError": False
    }


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    try:
        return get_order_by_id(order_id)
    except RuntimeError as e:
        return {
            "error_message": e,
            "found" : 0,
            "isError": True
        }


@app.get("/orders/{order_id}/parcels")
def get_parcel(order_id: str):
    return get_parcel_by_order_id(order_id)


@app.get("/parcels/{parcel_id}/events")
def get_events(parcel_id: str):
    return get_events_by_parcel_id(parcel_id)

