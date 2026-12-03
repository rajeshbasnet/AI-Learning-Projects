from collections.abc import Sequence

import ollama
from ollama import EmbedResponse

from catalog_finder.app.models.product import Product

OPENING_TEXT: dict[str, str] = {
    "clamshell": "Clamshell opening: the main compartment unzips flat on three sides and opens like a suitcase.",
    "top_load": "Top-loading: packed through an opening at the top, you reach down inside.",
    "zip_top": "Zip-top: the top edge closes with a zipper, accessed from the top.",
    "roll_top": "Roll-top: the top rolls down and buckles closed.",
    "panel_loading": "Panel-loading: the front panel unzips in a U shape.",
    "flap": "Flap-over opening: a cover flap folds over the top and fastens closed, like a messenger bag.",
}


def ingest_product_pipeline(products: list[Product]) -> Sequence[Sequence[float]]:
    texts: list[str] = []
    for product in products:
        opening = product.specs.opening
        opening_text = OPENING_TEXT.get(opening, f"Opening: {opening}.") if opening else ""

        text = f"search_document: {product.name}. {opening_text} {product.description}"

        if product.specs.laptop_max_in:
            text += f" Fits a laptop up to {product.specs.laptop_max_in} inches."

        texts.append(text.strip())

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
