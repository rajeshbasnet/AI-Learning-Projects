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
    """Get parcels from order id
    Use when you know the order ID to fetch parcels. e.g.O-218"""
    response = http.get(f"/orders/{order_id}/parcels")
    re = response.raise_for_status()
    return re.json()


@mcp.tool()
def get_events(parcel_id: str):
    """Get carrier events from parcel id
    Use when you know parcel ID. We need parcel ID to retrieve tracking no
    which will be used to fetch carrier events(has tracking no)."""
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
