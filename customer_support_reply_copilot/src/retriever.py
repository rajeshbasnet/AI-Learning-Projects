import heapq

from collections import defaultdict

import opensearchpy
from langchain_ollama import OllamaEmbeddings
from opensearchpy import OpenSearchException

from customer_support_reply_copilot.src.clients.opensearch_client import os_client
from customer_support_reply_copilot.src.models.customer_support import SearchResponse, CustomerSupport
from customer_support_reply_copilot.src.util import OLLAMA_BASE_URL


def _generate_search_query_embedding(query: str, intent: str) -> list[float]:
    embedding = OllamaEmbeddings(model="nomic-embed-text", base_url=OLLAMA_BASE_URL)
    try:
        vectors = embedding.embed_query(f"search_query: {query} ({intent})")
        return vectors
    except Exception as e:
        raise RuntimeError(f"Error while embedding. Message: {e}") from e


def _to_search_result(response):
    num_found = int(response["hits"]["total"]["value"])
    docs: list[CustomerSupport] = [CustomerSupport.model_validate(response["_source"]) for response in
                                   response["hits"]["hits"]]
    return SearchResponse(num_found=num_found, docs=docs)


def _perform_keyword_search(query: str, intent: str) -> SearchResponse:
    search_query = {
        "size": 10,
        "query": {
            "bool": {
                "must": [
                    {
                        "match": {
                            "intent": intent
                        }
                    },
                    {
                        "multi_match": {
                            "query": query,
                            "fields": ["instruction", "response"]
                        }
                    }
                ]
            }
        },
        "_source": {
            "excludes": "embedding"
        }
    }
    try:
        response = os_client.search(body=search_query, index="customer_support")
        return _to_search_result(response)
    except OpenSearchException as e:
        raise RuntimeError(f"OpenSearch ERROR: {e}") from e


def _perform_vector_search(vectors: list[float]) -> SearchResponse:
    search_query = {
        "size": 10,
        "query": {
            "knn": {
                "embedding": {
                    "vector": vectors,
                    "k": 10
                }
            }
        },
        "_source": {
            "excludes": "embedding"
        }
    }

    try:
        response = os_client.search(body=search_query, index="customer_support")
        return _to_search_result(response)
    except OpenSearchException as e:
        raise RuntimeError(f"OpenSearch ERROR: {e}") from e


def _build_reciprocal_ranking(keyword_search_results: list[CustomerSupport],
                              vector_search_results: list[CustomerSupport]) -> SearchResponse:
    ranks: dict[str, float] = defaultdict(float)
    docs_by_id: dict[str, CustomerSupport] = {}

    for results in (keyword_search_results, vector_search_results):
        for index, result in enumerate(results, start=1):
            ranks[result.id] += 1 / (60 + index)
            docs_by_id.setdefault(result.id, result)

    top_doc_ids = heapq.nlargest(3, ranks, key=lambda doc_id: ranks[doc_id])
    relevancy_documents = [docs_by_id[doc_id] for doc_id in top_doc_ids]
    return SearchResponse(num_found=len(relevancy_documents), docs=relevancy_documents)


def search_customer_support_examples(query: str, intent: str) -> SearchResponse:
    errors: list[str] = []
    vector_docs: list[CustomerSupport] = []
    keyword_docs: list[CustomerSupport] = []

    try:
        keyword_search_results = _perform_keyword_search(query, intent)
        keyword_docs = keyword_search_results.docs
    except RuntimeError as e:
        errors.append(str(e))

    try:
        vectors = _generate_search_query_embedding(query, intent)
        vector_search_results = _perform_vector_search(vectors)
        vector_docs = vector_search_results.docs
    except RuntimeError as e:
        errors.append(str(e))

    if len(errors) == 2:
        raise RuntimeError("Both keyword and vector search failed. " + " | ".join(errors))

    return _build_reciprocal_ranking(keyword_docs, vector_docs)


def get_support_examples_by_id(doc_id: str) -> SearchResponse:
    try:
        response = os_client.get(index="customer_support", id=doc_id, _source_excludes=["embedding"])
        return SearchResponse(num_found=1, docs=[CustomerSupport.model_validate(response["_source"])])
    except opensearchpy.NotFoundError as e:
        raise RuntimeError(f"Document not found. ERROR: {e}") from e
    except opensearchpy.OpenSearchException as e:
        raise RuntimeError(f"Search ERROR: {e}") from e

# if __name__ == "__main__":
#     qry = "I need to cancel my order"
#     intent = "cancel_order"
#     print(search_customer_support_examples(query=qry, intent=intent))
#     # print(get_support_examples_by_id("CSR-34427"))
