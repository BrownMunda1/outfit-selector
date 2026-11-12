from typing import TypedDict

class RetrievalItem(TypedDict):
    id: str
    description: str

class RetrievalHistory(TypedDict):
    retrieval_id: str
    query: str
    timestamp: str
    strategy: str
    retrieved_items: list[RetrievalItem]

class RetrievalPlan(TypedDict):
    required: bool
    strategy: str
    reuse_retrieval_id: str | None
    filters: dict
