from langchain_ollama import OllamaEmbeddings
from opensearchpy import OpenSearchException

from customer_support_reply_copilot.src.clients.opensearch_client import os_client
from customer_support_reply_copilot.src.models.search_rank import SearchRank
from customer_support_reply_copilot.src.models.customer_support import SearchResponse, CustomerSupport
from customer_support_reply_copilot.src.util import OLLAMA_BASE_URL


def _generate_search_query_embedding(query: str, intent: str) -> list[float]:
    embedding = OllamaEmbeddings(model="nomic-embed-text", base_url=OLLAMA_BASE_URL)
    vectors = embedding.embed_query(f"search_query: {query} ({intent})")
    return vectors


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
        num_found = int(response["hits"]["total"]["value"])
        docs: list[CustomerSupport] = [CustomerSupport.model_validate(response["_source"]) for response in
                                       response["hits"]["hits"]]
        return SearchResponse(num_found=num_found, docs=docs)
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}") from e


def _perform_vector_search(vectors: list[float]) -> SearchResponse:
    search_query = {
        "query": {
            "knn": {
                "embedding": {
                    "vector": vectors,
                    "k": 10
                }
            }
        }
    }

    try:
        response = os_client.search(body=search_query, index="customer_support")
        num_found = int(response["hits"]["total"]["value"])
        docs: list[CustomerSupport] = [CustomerSupport.model_validate(response["_source"]) for response in
                                       response["hits"]["hits"]]
        return SearchResponse(num_found=num_found, docs=docs)
    except OpenSearchException as e:
        raise RuntimeError(f"ERROR: {e}") from e


def _build_reciprocal_ranking(keyword_search_results: list[CustomerSupport],
                              vector_search_results: list[CustomerSupport]) -> SearchResponse:
    final_results: dict[str, SearchRank] = {}
    for index, keyword_result in enumerate(keyword_search_results, start=1):
        id = keyword_result.id
        keyword_rank: int = index
        vector_rank: int = next(
            (index for index, vector_result in enumerate(vector_search_results, start=1) if
             vector_result.id == id), 0)
        final_results[id] = SearchRank(keyword_rank=keyword_rank, vector_rank=vector_rank)

    for index, vector_result in enumerate(vector_search_results, start=1):
        id = vector_result.id
        if id not in final_results.keys():
            final_results[id] = SearchRank(
                keyword_rank=0,
                vector_rank=index
            )
    for key, value in final_results.items():
        print(key, value)

    ## Calculating ranks
    ranks = []
    print("\nRanks:")
    for key, result in final_results.items():
        id = key
        rank = (1 / 60 + result.keyword_rank) + (1 / 60 + result.vector_rank)
        ranks.append({"id": id, "score": rank})
    assert len(final_results) == len(ranks)

    eligible_ranks = sorted(ranks, key=lambda d: d["score"], reverse=True)[:3]
    search_result_grouped_by_id = {result.id: result for result in keyword_search_results}

    # todo: if keyword search result doesn't have all results we might get runtime error
    # todo: search from both search result to get result
    eligible_results = [search_result_grouped_by_id[rank["id"]] for rank in eligible_ranks]
    return SearchResponse(num_found=3, docs=eligible_results)


def search_customer_support_examples(query: str, intent: str):
    keyword_search_results = _perform_keyword_search(query, intent)
    vectors = _generate_search_query_embedding(query, intent)
    vector_search_results = _perform_vector_search(vectors)
    results = _build_reciprocal_ranking(keyword_search_results.docs, vector_search_results.docs)
    print([result.id for result in results.docs])


if __name__ == "__main__":
    qry = "I need to cancel my order"
    intent = "cancel_order"
    search_customer_support_examples(query=qry, intent=intent)
