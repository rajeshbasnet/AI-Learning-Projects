from pydantic import BaseModel


class SearchRank(BaseModel):
    keyword_rank: int
    vector_rank: int
