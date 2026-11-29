from fastapi import FastAPI
from order_investigation_deck.app.scripts.create_index_script import create_indices

create_indices()
app = FastAPI()

