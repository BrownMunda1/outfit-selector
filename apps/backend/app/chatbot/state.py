from typing import Annotated, TypedDict, Sequence
from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages

from chatbot.models.retrieval_state import RetrievalHistory, RetrievalItem, RetrievalPlan

class RetrievalState(TypedDict):
    retrieved_items: list[RetrievalItem]
    retrieval_history: Annotated[list[RetrievalHistory], ]
    retrieval_plan: RetrievalPlan

class ChatState(TypedDict):
    image_data: list[dict]
    messages: Annotated[Sequence[BaseMessage], add_messages]
