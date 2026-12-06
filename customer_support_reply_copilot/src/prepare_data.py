import csv
import random
from collections import defaultdict
from pathlib import Path
from typing import Any

from narwhals import Unknown
from pydantic import BaseModel

PARENT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PARENT_DIR / "data"

SEED = 10


class SplitRecords(BaseModel):
    indexing: list = []
    evalution: list = []


def group_records_by_intent(records: list[dict[str, Any]]) -> defaultdict:
    group = defaultdict(list)
    for record in records:
        group[record["intent"]].append(record)
    return group


def read_csv_records() -> list[dict[str, Any]]:
    records = []
    with open(DATA_DIR / "Customer_Support_Responses.csv", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for index, row in enumerate(reader, start=1):
            record_id = f"CSR-{random.randint(1, 100000)}"
            row["id"] = record_id
            records.append(row)
    return records


def generate_final_records(group_by_intent: defaultdict[Unknown, list]) -> SplitRecords:
    split_records: SplitRecords = SplitRecords()
    rng = random.Random(SEED)

    for key, rows in group_by_intent.items():
        random_index_list: list[int] = sorted(set(rng.sample(range(len(rows)), 6)))
        evaluation_set = []
        remaining = []
        for index, row in enumerate(rows, start=0):
            if index in random_index_list:
                evaluation_set.append(row)
            else:
                remaining.append(row)
        split_records.evalution.extend(evaluation_set)
        rng.shuffle(remaining)
        split_records.indexing.extend(remaining[:150]) # fetch 150 records but shuffled
    return split_records


def main() -> SplitRecords:
    records = read_csv_records()
    records_grouped_by_intent = group_records_by_intent(records)
    return generate_final_records(records_grouped_by_intent)

