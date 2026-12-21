from utils.llm import LLM
from langchain_core.messages import HumanMessage, AnyMessage, AIMessage
from chatbot.models.validate_recommendation_result import ValidationResult
from chatbot.models.recommendation_state import RecommendationItem
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompt_values import PromptValue
from chatbot.state import ChatState, ChatStateUpdate

def final_response_node(state: ChatState) -> ChatStateUpdate:

    user_query = extract_last_user_query(state["messages"]) # required for this node
    if not user_query:
        raise RuntimeError("Could not find the user query from conversation context")
    recommendations = state["unique_recommendations"]
    validation_result = state["validation_result"]

    prompt: PromptValue = create_prompt(user_query=user_query, recommendations=recommendations, validation_result=validation_result)

    result: AIMessage = LLM.invoke(prompt_value=prompt)

    return {
        "messages": [result]
    }


def create_prompt(user_query: str, recommendations: list[RecommendationItem], validation_result: ValidationResult) -> PromptValue:

    system_prompt = """You're part of an outfit selector app. You need to collate a response for the user. You will be provided the generated recommendations along with the validation result. Generated Recommendations are a list, each of which would contain the following:
    1. topwear: The top of the outfit.
    2. bottomwear: The bottom of the outfit
    3. accessories: The accessories generated along with the top and bottomwear.

    The validation result would contain:
    1. requested_outfit_count: The requested outfit count by the user. If no count is given, defaults to 3
    2. validated_outfit_count: The validated outfit count, excluding all duplicates
    3. reason: The reason of the result, which has some pre-defined values. 'success' means LLM was able to generate exact amount of requested outfits, 'retries_exceeded' means that LLM could not generate enough requested outfits even after several retries (this generally would happen if there aren't enough outfits uploaded by the user. In this case, you should show the available recommendations and also mention that not enough outfits were available to generate the required number of outfits. Never fabricate new outfits yourself.), 'duplicate_recommendations' means that the generated outfits contains duplicates, either within themselves or with the previous recommendation (this state would ideally never reach you).

    You would also be provided with the original user query, which would help you understand the exact ask and formulate a strong fundamental response. Make sure to include these in the response:
    1. The exact outfit from top to bottom along with acessories.
    2. Describe the outfit clearly and include any occasions in which the outfit would suit
    3. Do not add any non-user-friendly characters like json, backticks etc.
    4. Format the text accordingly wherever suitable and applicable.
    5. Never create new outfits from yourself. Strictly use the
    6. Ask for follow up questions!"""

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system", system_prompt
            ),
            (
                "human", """
                User Query:
                {user_query}

                Generated Recommendations:
                {generated_recommendations}

                Validation Result:
                {validation_result}"""
            )
        ]
    )

    messages = prompt.invoke(
        {
            "user_query": user_query,
            "generated_recommendations": recommendations,
            "validation_result": validation_result
        }
    )
    return messages

def extract_last_user_query(messages: list[AnyMessage]) -> str | None:
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            return str(message.content)
    return None
