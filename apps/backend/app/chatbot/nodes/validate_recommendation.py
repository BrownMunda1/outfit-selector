from chatbot.models.recommendation_state import RecommendationItem
from chatbot.models.validate_recommendation_result import ValidationResult
from chatbot.state import ChatState, ChatStateUpdate

def validate_recommendation_node(state: ChatState) -> ChatStateUpdate:

    current_recommendation: list[RecommendationItem] = state["recommendation"]["recommendations"]

    unique_within_current_batch, repeated_within_current_batch = segregate_unique_and_repeated_recommendations_within_current_batch(current_recommendation)

    requested_outfit_count = state["requested_outfit_count"]

    recommendation_history = state.get("recommendation_history")
    if not recommendation_history:
        num_recommendations: int = len(unique_within_current_batch)
        validation_reason = "success"
        generation_reason = state["generation_reason"]
        if num_recommendations < requested_outfit_count:
            generation_reason = "duplicate_recommendations" # TODO: introduce a new generation_reason for insufficient outfit generations. This is an edge case and is less likely to happen.
            validation_reason = "duplicate_recommendations" # TODO: Same for validation. insufficient outfits calls for another LLM call
            if state["recommendation_retry_count"] >= 2:
                validation_reason = "retries_exceeded"

        state_update: ChatStateUpdate = {
            "unique_recommendations": unique_within_current_batch,
            "repeated_recommendations": repeated_within_current_batch,
            "generation_reason": generation_reason,
            "validation_result": ValidationResult(requested_outfit_count=requested_outfit_count, validated_outfit_count=num_recommendations, reason=validation_reason)
        }
        if validation_reason == "success" or validation_reason == "retries_exceeded":
            state_update["recommendation_history"] = [state["recommendation"]] # TODO: Create new recommendation batch with unique recommendations and other metadata from original object
        return state_update

    last_recommendation: list[RecommendationItem] = recommendation_history[-1]["recommendations"]

    repeated_recommendations: list[RecommendationItem] = get_repeated_recommendations(unique_within_current_batch, repeated_within_current_batch, last_recommendation)
    unique_recommendations: list[RecommendationItem] = get_unique_recommendations(unique_within_current_batch, repeated_recommendations)

    validated_outfit_count = len(unique_recommendations)

    validation_reason = "success"
    generation_reason = state["generation_reason"]
    if requested_outfit_count > validated_outfit_count:
        # Mongo call for total possible combinations. This is not yet possible since one entry in DB can have one or more fields (towpear, bottomwear, accessories) set. We'll assume that the recommendations are repeated
        validation_reason = "duplicate_recommendations"
        generation_reason = "duplicate_recommendations"
        if state["recommendation_retry_count"] >= 2:
            validation_reason = "retries_exceeded"


    validation_result = ValidationResult(requested_outfit_count=requested_outfit_count, validated_outfit_count=validated_outfit_count, reason=validation_reason)

    state_update: ChatStateUpdate = {
        "unique_recommendations": unique_recommendations,
        "repeated_recommendations": repeated_recommendations,
        "validation_result": validation_result,
        "generation_reason": generation_reason,
    }
    if validation_reason == "success" or validation_reason == "retries_exceeded":
        state_update["recommendation_history"]=[state["recommendation"]] # TODO: Create new recommendation batch with unique recommendations and other metadata from original object

    return state_update

def segregate_unique_and_repeated_recommendations_within_current_batch(current_recommendation: list[RecommendationItem]) -> tuple[list[RecommendationItem], list[RecommendationItem]]:
    unique: list[RecommendationItem] = []
    repeated: list[RecommendationItem] = []
    for curr_rec in current_recommendation:
        found: bool = False
        for rec in unique:
            if is_same_recommendation(curr_rec, rec):
                found = True
                repeated.append(curr_rec)
                break
        if not found:
            unique.append(curr_rec)

    return unique, repeated

def get_repeated_recommendations(unique_recommendations_within_current_batch: list[RecommendationItem], repeated_recommendations_within_current_batch: list[RecommendationItem], last_recommendation: list[RecommendationItem]) -> list[RecommendationItem]:

    repeated_recommendations: list[RecommendationItem] = repeated_recommendations_within_current_batch.copy()
    for curr_rec in unique_recommendations_within_current_batch:
        for last_rec in last_recommendation:
            if is_same_recommendation(rec1=curr_rec, rec2=last_rec) and not any([rec for rec in repeated_recommendations if is_same_recommendation(rec, curr_rec)]):
                repeated_recommendations.append(curr_rec)
    return repeated_recommendations

def get_unique_recommendations(current_recommendation: list[RecommendationItem], repeated_recommendation: list[RecommendationItem]) -> list[RecommendationItem]:
    return [curr for curr in current_recommendation if not any(is_same_recommendation(curr, repeat) for repeat in repeated_recommendation)] # Could've also checked the IDs directly

def is_same_recommendation(rec1: RecommendationItem, rec2: RecommendationItem) -> bool:
    return rec1["topwear"]==rec2["topwear"] and rec1["bottomwear"]==rec2["bottomwear"] and set(rec1["accessories"])==set(rec2["accessories"])
