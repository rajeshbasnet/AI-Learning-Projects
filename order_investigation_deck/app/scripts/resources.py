INDEX_ALIAS = {
    "orders": {
        "alias": "ORDER",
        "writable_alias" : "ORDER_W",
        "template_file": "order_template.json"
    },
    "parcels": {
        "alias": "PARCEL",
        "writable_alias" : "PARCEL_W",
        "template_file": "parcel_template.json"

    },
    "carrier_events": {
        "alias": "CARRIER_EVENTS",
        "writable_alias" : "CARRIER_EVENTS_W",
        "template_file": "carrier_events_template.json"
    }
}

WRITABLE_ALIAS_KEY = "writable_alias"
ALIAS_KEY = "alias"
TEMPLATE_FILE_KEY = "template_file"