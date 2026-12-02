import sys
from fastmcp import FastMCP
from httpx import Client

mcp = FastMCP("Order desk")
http = Client(base_url="http://localhost:8000", timeout=10.0)


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Get one order and its lines (line_id, item name, quantity).
    Use when you know the order ID, for example O-218. to fetch orders """
    response = http.get(f"/orders/{order_id}")
    re = response.raise_for_status()
    return re.json()


@mcp.tool()
def get_parcels(order_id: str):
    """Get all parcels using order_id. Returns each parcel's items, carrier, warehouse, created_at, tracking_no, contents.
    Contents inside parcel has line_id and qty(quantity). Use line_id and qty inside contents of parcel to verify qty of
    orders shipped into parcel.Order might contain 2 qty item but only one item might be inside parcel. An order can ship
    in multiple parcels. Use this to find which parcel contains a specific item or use it to find tracking details with that parcel's tracking_no.
    An order can be shipped into two parcel so if one parcel is 'delivered' the order status changes to 'delivered' however
    another parcel might be in 'picked' status. So we need to check tracking details even if order status is 'delivered'
    Use when you know the order_id to fetch parcels details. e.g.O-218"""
    response = http.get(f"/orders/{order_id}/parcels")
    re = response.raise_for_status()
    return re.json()


@mcp.tool()
def get_events(parcel_id: str):
    """Get tracking details from parcel id
    Returns all tracking details like event type, tracking status, event_id and location. A parcel will have
    multiple tracking status based on shipment (label_created, picked_up, in_transit, out_for_delivery, delivered).
    An order can be shipped into two parcel so if one parcel is 'delivered' the order status changes to 'delivered' however
    another parcel might be in 'picked' status. So we need to check tracking details even if order status is 'delivered'
    Use when you know parcel_id in order to fetch tracking details. e.g. PK-77"""
    response = http.get(f"/parcels/{parcel_id}/events")
    re = response.raise_for_status()
    return re.json()


@mcp.tool()
def search_orders(customer_id: str | None, item: str | None, placed_from: str | None, placed_to: str | None):
    """Search orders using its properties customer_id, item, placed_at.
    Use when you know any of these fields customer_id, item, placed_from, placed to
    is being passed to search orders. These fields are optional fields so we can pass
    one or more fields at a time."""
    response = http.get(
        f"/orders/search?customer_id={customer_id}&item={item}&placed_from={placed_from}&placed_to={placed_to}")
    re = response.raise_for_status()
    return re.json()


if __name__ == "__main__":
    print("order-desk MCP server starting", file=sys.stderr)
    mcp.run()
