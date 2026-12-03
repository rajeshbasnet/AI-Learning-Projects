import json

from pathlib import Path
from typing import Any

from opensearchpy import OpenSearchException

from catalog_finder.app.clients.opensearch_client import os_client
from catalog_finder.app.models.product import Product, ProductWithEmbedding
from catalog_finder.app.scripts.ingest import ingest_product_pipeline

PARENT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PARENT_DIR / "data"


def bulk_index_catalog_products():
    _create_indices()

    with open(DATA_DIR / "products.json", "r", encoding="utf-8") as product_file:
        products_json = json.load(product_file)
        products: list[Product] = [Product(**product) for product in products_json]

        vectors = ingest_product_pipeline(products)
        bulk_index_products = []

        for index, product in enumerate(products, start=0):
            product_with_embedding = ProductWithEmbedding(**product.model_dump(), embedding=vectors[index])
            indexing_data: list[Any] = [
                {"index": {"_index": "PRODUCT_W", "_id": product.sku}},
                product_with_embedding.model_dump_json()
            ]
            bulk_index_products.extend(indexing_data)

    if bulk_index_products:
        _bulk_index(bulk_index_products)
        print("Bulk indexing completed successfully")

def _bulk_index(products_with_embedding: list) -> None:
    try:
        os_client.bulk(body=products_with_embedding, index="PRODUCT_W")
        ## todo: handle failures
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}")


def _create_indices():
    try:
        if os_client.indices.exists(index="products"):
            return

        os_client.indices.create(index="products")
        os_client.indices.update_aliases(body={
            "actions": [
                {
                    "add": {
                        "index": "products",
                        "alias": "PRODUCT"
                    }
                },
                {
                    "add": {
                        "index": "products",
                        "alias": "PRODUCT_W",
                        "is_write_index": True
                    }
                }
            ]
        })
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}")



