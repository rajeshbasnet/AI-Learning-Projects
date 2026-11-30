from fastapi import FastAPI
from order_investigation_deck.app.scripts.create_index_script import create_indices
from order_investigation_deck.app.scripts.bulk_index_test_data import bulk_index_filler_data

create_indices()
bulk_index_filler_data()
app = FastAPI()

