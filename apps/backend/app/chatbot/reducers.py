from chatbot.constants import MAX_RECOMMENDATION_HISTORY_ITEMS, MAX_RETRIEVAL_HISTORY_ITEMS
from chatbot.models.recommendation_state import RecommendationBatch
from chatbot.models.retrieval_state import RetrievalHistory

def retrieval_history_reducer(base_items: list[RetrievalHistory], new_items: list[RetrievalHistory]):
    base_items = base_items or []
    new_items = new_items or []
    result = base_items + [item for item in new_items]
    if len(result) > MAX_RETRIEVAL_HISTORY_ITEMS:
        curr_len = len(result)
        num_to_delete = curr_len - MAX_RETRIEVAL_HISTORY_ITEMS
        result = result[num_to_delete:]
    return result

def recommendation_history_reducer(base_items: list[RecommendationBatch], new_items: list[RecommendationBatch]):
    base_items = base_items or []
    new_items = new_items or []
    result = base_items + [item for item in new_items]
    if len(result) > MAX_RECOMMENDATION_HISTORY_ITEMS:
        curr_len = len(result)
        num_to_delete = curr_len - MAX_RECOMMENDATION_HISTORY_ITEMS
        result = result[num_to_delete:]
        result = result[1:]
    return result
