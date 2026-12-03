from collections.abc import Sequence

import ollama
from ollama import EmbedResponse

from catalog_finder.app.models.product import Product


def ingest_product_pipeline(products: list[Product]) -> Sequence[Sequence[float]]:
    texts: list[str] = []
    for product in products:
        text: str = f"""search_document: {product.name}. {product.description} Opening: {product.specs.opening}. {product.specs.laptop_max_in and f'Laptop up to {product.specs.laptop_max_in} inches.'}"""
        texts.append(text)

    if not texts:
        raise RuntimeError("Cannot find list of text to embed.")

    return _embed_texts(texts)


def _embed_texts(texts: list[str]) -> Sequence[Sequence[float]]:
    batch: EmbedResponse = ollama.embed(
        model="nomic-embed-text",
        input=texts
    )
    embeddings = batch.embeddings
    assert len(embeddings) == len(texts) and all(len(vector) == 768 for vector in embeddings)
    return embeddings
