from typing import TypedDict, Literal, NotRequired

class RetrievalItem(TypedDict):
    id: str
    description: str

class RetrievalHistory(TypedDict):
    retrieval_id: str
    query: str
    timestamp: str
    strategy: Literal["fresh", "enhance"]
    retrieved_items: list[RetrievalItem]
    source_retrieval_id: str | None

class RetrievalFilters(TypedDict):
    topwear_choices: NotRequired[list[str]]
    bottomwear_choices: NotRequired[list[str]]
    accessories_choices: NotRequired[list[str]]

class RetrievalPlan(TypedDict):
    strategy: Literal["fresh", "enhance", "none"]
    source_retrieval_id: str | None
    filters: RetrievalFilters

class Clothing(TypedDict):
    id: str
    source_document_id: str
    description: str

class SegregatedClothingParts(TypedDict):
    topwears: list[Clothing]
    bottomwears: list[Clothing]
    accessories: list[Clothing]
