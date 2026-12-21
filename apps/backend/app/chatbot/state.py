from chatbot.models.validate_recommendation_result import ValidationResult
from typing import Annotated, TypedDict, NotRequired, Literal
from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages

from chatbot.models.recommendation_state import RecommendationBatch, RecommendationItem #, RecommendationHistory
from chatbot.models.retrieval_state import RetrievalHistory, RetrievalItem, RetrievalPlan, SegregatedClothingParts
from chatbot.reducers import recommendation_history_reducer, retrieval_history_reducer

class RetrievalState(TypedDict):
    retrieved_items: NotRequired[list[RetrievalItem]]
    retrieval_history: NotRequired[Annotated[list[RetrievalHistory], retrieval_history_reducer]]
    retrieval_plan: NotRequired[RetrievalPlan]
    segregated_clothing_parts: NotRequired[SegregatedClothingParts]

class RecommendationState(TypedDict):
    generation_reason: NotRequired[Literal["new_retrieval", "duplicate_recommendations"]]
    recommendation_retry_count: NotRequired[int]
    recommendation: NotRequired[RecommendationBatch]
    recommendation_history: NotRequired[Annotated[list[RecommendationBatch], recommendation_history_reducer]] # TODO: No separate history class for recommendations as of now

class ValidateRecommendationState(TypedDict):
    unique_recommendations: NotRequired[list[RecommendationItem]]
    repeated_recommendations: NotRequired[list[RecommendationItem]]
    validation_result: NotRequired[ValidationResult]

class ChatState(TypedDict, RetrievalState, RecommendationState, ValidateRecommendationState):
    messages: Annotated[list[AnyMessage], add_messages]
    requested_outfit_count: int # number of outfits requested by the user

class ChatStateUpdate(TypedDict, total=False):
    messages: list[AnyMessage]
    requested_outfit_count: int
    retrieved_items: list[RetrievalItem]
    retrieval_history: list[RetrievalHistory]
    retrieval_plan: RetrievalPlan
    segregated_clothing_parts: SegregatedClothingParts
    recommendation: RecommendationBatch
    recommendation_history: list[RecommendationBatch]
    generation_reason: Literal["new_retrieval", "duplicate_recommendations"]
    unique_recommendations: list[RecommendationItem]
    repeated_recommendations: list[RecommendationItem]
    validation_result: ValidationResult
    recommendation_retry_count: int
