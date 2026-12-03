from typing import Sequence

from pydantic import BaseModel, Field


class Spec(BaseModel):
    laptop_max_in: int | None = None
    volume_l: int
    weight_kg: float
    opening: str
    water_resistance: str


class Variant(BaseModel):
    variant_id: str
    color: str
    price: float
    in_stock: bool


class Product(BaseModel):
    sku: str
    name: str
    brand: str
    model_code: str
    category: str
    description: str
    specs: Spec
    variants: list[Variant]

class ProductWithEmbedding(Product):
    embedding: Sequence[float] | None = None


class ProductResultWithScore(Product):
    score: float| None = None