from typing import Any

import ollama

from opensearchpy import OpenSearchException

from catalog_finder.app.clients.opensearch_client import os_client

EMBEDDING_EXCLUSION_QUERY = {"excludes": "embedding"}


def perform_keyword_search(search_query: str) -> list[dict[str, Any]]:
    multi_match_search: dict = {"query": {
        "multi_match": {
            "query": f"{search_query}",
            "fields": ["name", "description", "model_code"]
        }
    }, "_source": EMBEDDING_EXCLUSION_QUERY}

    return search_os(search_query=multi_match_search, index_name="PRODUCT")


def perform_meaning_search(search_query: str) -> list[dict[str, Any]]:
    vector = ollama.embed(model="nomic-embed-text", input=[f"search_query: {search_query}"])['embeddings'][0]

    knn_search_query: dict[str, Any] = {
        "query": {
            "knn": {
                "embedding": {
                    "vector": vector,
                    "k": 5
                }
            }
        }, "_source": EMBEDDING_EXCLUSION_QUERY
    }

    return search_os(search_query=knn_search_query, index_name="PRODUCT")


def search_os(search_query: dict[str, Any], index_name: str) -> list[dict[str, Any]]:
    try:
        response = os_client.search(body=search_query, index=index_name)
        source_list = response["hits"]["hits"]
        return source_list
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}")
