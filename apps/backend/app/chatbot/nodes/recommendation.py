from zoneinfo import ZoneInfo
import uuid
import json
from datetime import datetime

from utils.llm import LLM
from chatbot.structured_outputs.recommendation import RecommendationStructuredOutput
from chatbot.models.recommendation_state import RecommendationItem, RecommendationBatch

from chatbot.models.retrieval_state import SegregatedClothingParts
from langchain_core.messages import AnyMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompt_values import PromptValue
from chatbot.state import ChatState, ChatStateUpdate

def recommendation_node(state: ChatState) -> ChatStateUpdate:
    user_query = extract_last_user_query(state["messages"]) # required for this node
    if not user_query:
        raise RuntimeError("Could not find the user query from conversation context")
    segregated_clothing_parts = state["segregated_clothing_parts"] # required for this node
    generation_reason = state["generation_reason"] # required for this node
    repeated_recommendations = state.get("repeated_recommendations") # Not required for this node, keep default as None
    unique_recommendations = state.get("unique_recommendations") # Not required for this node, keep default as None
    retry_count = state["recommendation_retry_count"] # required for this node
    validation_result = state.get("validation_result") # Not required for this node, keep default as None
    requested_outfit_count = state["requested_outfit_count"] # required for this node

    num_outfits_to_generate = requested_outfit_count

    if generation_reason == "duplicate_recommendations":
        if validation_result is None:
            raise RuntimeError("validation_result cannot be None for generation_reason = duplicate_recommendations")
        num_outfits_to_generate = validation_result.requested_outfit_count - validation_result.validated_outfit_count

    if num_outfits_to_generate <= 0:
        print("No Outfits to Generate. Skipping")
        return {}

    prompt = create_prompt(user_query, segregated_clothing_parts, generation_reason, repeated_recommendations, unique_recommendations, num_outfits_to_generate)

    result: RecommendationStructuredOutput = LLM.invoke(prompt_value=prompt, structured_output_class=RecommendationStructuredOutput)

    # Add IDs

    recommendations: list[RecommendationItem] = []
    for rec in result.recommendations:
        recommendation_id = str(uuid.uuid7())
        recommendations.append({
            "recommendation_id": recommendation_id,
            "topwear": rec.topwear,
            "bottomwear": rec.bottomwear,
            "accessories": rec.accessories
        })

    batch_id = str(uuid.uuid7())
    recommendation_batch: RecommendationBatch = {
        "batch_id": batch_id,
        "timestamp": datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(),
        "recommendations": recommendations,
    }


    if generation_reason == "duplicate_recommendations":
        retry_count+=1

    return {
        "recommendation_retry_count": retry_count,
        "recommendation": recommendation_batch,
    }



def create_prompt(user_query: str | None, segregated_clothing_parts: SegregatedClothingParts, generation_reason: str, repeated_recommendations: list[RecommendationItem] | None, unique_recommendations: list[RecommendationItem] | None, num_outfits_to_generate: int) -> PromptValue:

    repeated_recommendations_context = [
        {
            "topwear": rec["topwear"],
            "bottomwear": rec["bottomwear"],
            "accessories": rec["accessories"]
        } for rec in repeated_recommendations
    ] if repeated_recommendations else []

    unique_recommendations_context = [
        {
            "topwear": rec["topwear"],
            "bottomwear": rec["bottomwear"],
            "accessories": rec["accessories"]
        } for rec in unique_recommendations
    ] if unique_recommendations else []

    system_prompt = """Your task is to generate clothing outfits. You will be provided with retrieved wardrobe items according to user's query. You have to generate exactly {num_outfits_to_generate} outfits."""

    if generation_reason == "duplicate_recommendations":
        system_prompt += """Previously generated recommendations were duplicate, so you will be provided with the duplicate recommendations that you suggested last time. You will also be provided with the unique recommendations from the last time. Make sure you do not suggest anything from the unique recommendations. """

    system_prompt += """Apart from these, you will also be provided with the user query itself, to help understand the exact ask. Each retrieved wardrobe will include the ID, source document ID and the description, which would describe these things:
    1. topwear: The upper clothing of the outfit. example - shirts, tshirts, crop tops etc
    2. bottomwear: The lower clothing of the outfit. example - jeans, pajama, pants, skirts etc
    3. accessories: The add-ons on to the outfit. example - chains, bracelets, rings, shoes etc

    You will generate recommendations in batches of the number of outfits requested. Each item in the batch should follow the following schema:
    1. recommendations: this is a list. each item in this list should follow this schema:
        a. topwear: contains the id, source_document_id and description of the topwear of the outfit
        b. bottomwear: contains the id, source_document_id and description of the bottomwear of the outfit
        c. accessories: this is a list, and each item in the list should contain the id, source_document_id and description of the accessories which would suit the topwear and bottomwear

    Make sure to include the IDs of the topwears, bottomwears and accessories and their corresponding source document IDs correctly. Never invent clothing IDs. Only select outfits from the provided wardrobe. Ensure the selected items belong to their respective clothing categories. Generate exactly the number of recommendations/additional recommendations requested.

    Generate Outfits that are meaningful, matches the user's demand."""

    if generation_reason == "duplicate_recommendations":
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system", system_prompt
                ),
                (
                    "human", """
                    User Query:
                    {user_query}

                    Wardrobe Items:
                    {segregated_clothing_parts}

                    Duplicate Recommendations:
                    {duplicate_recommendations}

                    Unique Recommendations:
                    {unique_recommendations}"""
                )
            ]
        )

    else:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system", system_prompt
                ),
                (
                    "human", """
                    User Query:
                    {user_query}

                    Wardrobe Items:
                    {segregated_clothing_parts}"""
                )
            ]
        )

    if generation_reason == "duplicate_recommendations":
        messages: PromptValue = prompt.invoke(
            {
                "num_outfits_to_generate": num_outfits_to_generate,
                "user_query": user_query,
                "segregated_clothing_parts": json.dumps(segregated_clothing_parts, ensure_ascii=False),
                "duplicate_recommendations": json.dumps(repeated_recommendations_context, ensure_ascii=False),
                "unique_recommendations": json.dumps(unique_recommendations_context, ensure_ascii=False)
            }
        )
    else:
        messages: PromptValue = prompt.invoke(
            {
                "num_outfits_to_generate": num_outfits_to_generate,
                "user_query": user_query,
                "segregated_clothing_parts": json.dumps(segregated_clothing_parts, ensure_ascii=False),
            }
        )

    return messages


def extract_last_user_query(messages: list[AnyMessage]) -> str | None:
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            return str(message.content)
    return None
