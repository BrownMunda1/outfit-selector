from typing import TypedDict, NotRequired

from chatbot.models.retrieval_state import RetrievalItem, Clothing

class RecommendationItem(TypedDict):
    recommendation_id: str
    topwear: Clothing
    bottomwear: Clothing
    accessories: list[Clothing]

class RecommendationBatch(TypedDict):
    batch_id: str
    timestamp: str
    retrieval_id: NotRequired[str]
    recommendations: list[RecommendationItem]
