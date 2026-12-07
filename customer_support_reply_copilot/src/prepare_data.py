import csv
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from narwhals import Unknown
from pydantic import BaseModel

from customer_support_reply_copilot.src.models.customer_support import CustomerSupport

PARENT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PARENT_DIR / "data"

SEED = 10


class SplitRecords(BaseModel):
    indexing: list[CustomerSupport] = []
    evalution: list[CustomerSupport] = []


def _group_records_by_intent(records: list[dict[str, Any]]) -> defaultdict:
    group = defaultdict(list)
    for record in records:
        group[record["intent"]].append(record)
    return group


def _read_csv_records() -> list[dict[str, Any]]:
    records = []
    with open(DATA_DIR / "Customer_Support_Responses.csv", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for index, row in enumerate(reader, start=1):
            record_id = f"CSR-{random.randint(1, 100000)}"
            row["id"] = record_id
            row["instruction"] = _normalize_text(row["instruction"])
            row["response"] = _normalize_text(row["response"])
            records.append(row)
    return records


def _normalize_slot(match: re.Match[str]) -> str:
    slot = match.group(1).lower().strip()
    return slot.replace(" ", "_")


def _normalize_text(text: str):
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\\r|\\n1|\\n2|\\n", "", text)
    return re.sub(r"\{\{(.*?)\}\}", _normalize_slot, text)


def _generate_final_records(group_by_intent: defaultdict[Unknown, list]) -> SplitRecords:
    split_records: SplitRecords = SplitRecords()
    rng = random.Random(SEED)

    for key, rows in group_by_intent.items():
        random_index_list: list[int] = sorted(set(rng.sample(range(len(rows)), 6)))
        evaluation_set = []
        remaining = []
        for index, row in enumerate(rows, start=0):
            if index in random_index_list:
                evaluation_set.append(CustomerSupport(**row))
            else:
                remaining.append(CustomerSupport(**row))
        split_records.evalution.extend(evaluation_set)
        rng.shuffle(remaining)
        split_records.indexing.extend(remaining[:150])  # fetch 150 records but shuffled
    return split_records


def generate_customer_support_records() -> SplitRecords:
    records = _read_csv_records()
    records_grouped_by_intent = _group_records_by_intent(records)
    return _generate_final_records(records_grouped_by_intent)


if __name__ == "__main__":
    print(generate_customer_support_records().indexing[0])
