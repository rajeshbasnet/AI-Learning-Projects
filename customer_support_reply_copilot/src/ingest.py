import os
import json
from pathlib import Path

from langchain_ollama import OllamaEmbeddings

from customer_support_reply_copilot.src.clients.opensearch_client import os_client
from customer_support_reply_copilot.src.models.customer_support import CustomerSupport
from customer_support_reply_copilot.src.prepare_data import (generate_customer_support_records, SplitRecords)
from customer_support_reply_copilot.src.util import OLLAMA_BASE_URL

PARENT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PARENT_DIR / "data"
CUSTOMER_SUPPORT_RESPONSE_FILE_PATH_WRITE = DATA_DIR / "customer_response_with_embedding.json"


def _setup_os_configs():
    os_client.indices.create(index="customer_support")
    os_client.indices.update_aliases(body={
        "action": [
            {
                "add": {
                    "index": "customer_support",
                    "alias": "CUSTOMER_SUPPORT_W",
                    "is_write_index": True
                }
            },
            {
                "add": {
                    "index": "customer_support",
                    "alias": "CUSTOMER_SUPPORT"
                }
            }
        ]
    })


def _build_embedding_for_each_indexing_records(indexing_records: list[CustomerSupport]) -> None:
    ollama_embedding = OllamaEmbeddings(model="nomic-embed-text", dimensions=768, base_url=OLLAMA_BASE_URL)

    for index, record in enumerate(indexing_records, start=0):
        print(f"Processing [{index}/{len(indexing_records)}] indexing records.")
        vectors = ollama_embedding.embed_query(f"search_document: {record.instruction}")
        record.embedding = vectors

    with open(CUSTOMER_SUPPORT_RESPONSE_FILE_PATH_WRITE, "w", encoding="utf-8") as file:
        json.dump([rec.model_dump() for rec in indexing_records], file, indent=2, ensure_ascii=False)


def ingest_customer_support_indexing_records():
    indexing_records_os: list = []
    split_records: SplitRecords = SplitRecords()

    if not os.path.exists(CUSTOMER_SUPPORT_RESPONSE_FILE_PATH_WRITE):
        print("Building indexing records as file doesn't exist.")
        split_records = generate_customer_support_records()
        _build_embedding_for_each_indexing_records(split_records.indexing)
    else:
        print("Indexing records file exists. Not need for build.")
        with open(CUSTOMER_SUPPORT_RESPONSE_FILE_PATH_WRITE, "r", encoding="utf-8") as file:
            indexing_records = json.load(file)
            print(f"Indexing Records count: {len(indexing_records)}")
            split_records.indexing = [CustomerSupport(**record) for record in indexing_records]

    # build bulk records
    for indexing_record in split_records.indexing:
        indexing_records_os.append({"index": {"_index": "customer_support", "_id": indexing_record.id}})
        indexing_records_os.append(indexing_record.model_dump(mode="json"))

    if len(indexing_records_os) >= 2:
        response = os_client.bulk(body=indexing_records_os, index="customer_support")
        print(response["errors"])


if __name__ == "__main__":
    ingest_customer_support_indexing_records()