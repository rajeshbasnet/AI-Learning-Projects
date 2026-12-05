import csv
import random
import re
import pandas as pd

from pathlib import Path

from customer_support_reply_copilot.src.models.customer_support import CustomerSupport

PARENT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PARENT_DIR / "data"

def normalize_instruction(instruction: str):
    instruction = instruction.strip()
    instruction = re.sub(r"\{\{.*?\}\}", "slot", instruction)
    instruction = re.sub(r"\s+", " ", instruction).strip()
    return instruction

def read_csv_dataframes():
    df = pd.read_csv(DATA_DIR / "Customer_Support_Responses.csv")
    df.insert(0, "id", f"CSR-{random.randint(1, 100000)}")
    df["normalized_instruction"] = df["instruction"].map(normalize_instruction)


def read_csv_records():
    with open(DATA_DIR / "Customer_Support_Responses.csv", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        records = []
        for index, row in enumerate(reader, start=1):
            record_id = f"CSR-{random.randint(1, 100000)}"
            row["id"] = record_id

            record = CustomerSupport(**row)
            records.append(record)
    return records


if __name__ == "__main__":
    read_csv_dataframes()
