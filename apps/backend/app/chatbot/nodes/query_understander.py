from langchain_core.prompt_values import ChatPromptValue, PromptValue
from chatbot.models.recommendation_state import RecommendationBatch
from langchain_core.messages import AnyMessage
from typing import cast
import json
from langchain_core.prompts import ChatPromptTemplate
from chatbot.structured_outputs.retrieval_plan import RetrievalPlanStructuredOutput
from utils.llm import LLM
from chatbot.state import ChatState, ChatStateUpdate
from chatbot.models.retrieval_state import RetrievalPlan, RetrievalFilters, RetrievalHistory

def query_understander_node(state: ChatState) -> ChatStateUpdate:
    user_query_message = state["messages"][-1]
    retrieval_history = state["retrieval_history"]
    current_recommendation = state["recommendation"]
    recommendation_history = state["recommendation_history"]

    prompt = create_prompt(user_query_message, retrieval_history, current_recommendation, recommendation_history)

    result: RetrievalPlanStructuredOutput = LLM.invoke(prompt_value=prompt, structured_output_class=RetrievalPlanStructuredOutput)

    strategy = result.strategy
    source_retrieval_id = result.source_retrieval_id
    filters = result.filters
    requested_outfit_count = result.requested_outfit_count

    # simple validatiion of results
    if (strategy in ("fresh", "none") and source_retrieval_id is not None) or (strategy == "enhance" and source_retrieval_id is None):
        raise RuntimeError("LLM Results not correct")


    retrieval_plan: RetrievalPlan = {
        "strategy": result.strategy,
        "source_retrieval_id": result.source_retrieval_id,
        "filters": cast(RetrievalFilters, result.filters.model_dump(exclude_none=True))
    }

    return {
        "retrieval_plan": retrieval_plan,
        "requested_outfit_count": requested_outfit_count
    }

def create_prompt(user_query_message: AnyMessage, retrieval_history: list[RetrievalHistory], current_recommendation: RecommendationBatch, recommendation_history: list[RecommendationBatch]) -> PromptValue:

    retrieval_history_context = [
        {
            "retrieval_id": item["retrieval_id"],
            "query": item["query"],
            "strategy": item["strategy"],
            "source_retrieval_id": item["source_retrieval_id"],
            "timestamp": item["timestamp"],
            "num_retrieved_items": len(item["retrieved_items"])
        }
        for item in retrieval_history
    ]

    system_prompt = """Your task is to understand what does the user intends to ask. You have certain information to help you doing so.
    Retrieval History: This contains the history of the wardrobe items which were retrieved according to all previous queries by the user
    Recommendation Items: These are the recommended outfits to the previous user query
    Recommendation History: This contains the history of the recommended outfits to the user for all previous queries

    Use this information to understand what does the user demand and create a Retrieval Plan for the same. Follow these guidelines for the Retrieval Plan generation:
    1. strategy: This field denotes the retrieval strategy, taking values of 'fresh', 'enhance' or 'none'. 'fresh' means a total new retrieval, irrespective of previous retrievals and recommendations. 'enhance' means adding-on to the previous retrieval and merging the extracted wardrobe items for a better recommendation. 'none' means there is no need for any retrieval, meaning existing retrieved_items must be sufficient to generate recommendations
    2. source_retrieval_id: This field denotes the retrieval_id of the retrieval item which should be used to retrieve items for this query. In the case when strategy = 'enhance', this field must have the corresponding value. The value should correspond to a valid existing item in retrieval_history, preferably the last retrieval items. For other strategies, its value will be None
    3. filters: This field denotes what filters would be there for the required retrieval, if any. Filters can be thought of as database query parameters which can be used to extract wardrobe items stored. Filters should include:
        topwear_choices: Filter for the topwear of the outfit
        bottomwear_choices: filter for the bottomwear of the outfit
        accessories_choices: filter for the accessories for the outfit
    4. requested_outfit_count: This fields denotes the number of outfits requested by the user. If no number has been explicitly mentioned, keep default as 3.
    Note that an omitted filter field (value=None) means that there is no restriction on that aspect of the outfit. A populated field restricts the retrieval to specified choices. filters are irrelevant when strategy = 'none'
    """

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system", system_prompt
            ),
            (
                "human", """
                User Query:
                {user_query}

                Retrieval History:
                {retrieval_history}

                Current Recommendations:
                {current_recommendation}

                Recommendation History:
                {recommendation_history}"""
            )
        ]
    )

    messages: PromptValue = prompt.invoke(
        {
            "user_query": user_query_message.content,
            "retrieval_history": json.dumps(retrieval_history_context, ensure_ascii=False),
            "current_recommendation": json.dumps(current_recommendation, ensure_ascii=False),
            "recommendation_history": json.dumps(recommendation_history, ensure_ascii=False)
        }
    )

    return messages
