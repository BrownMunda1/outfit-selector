from langchain_core.messages import AnyMessage, HumanMessage
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

from chatbot.models.retrieval_state import RetrievalItem, RetrievalHistory, SegregatedClothingParts
from integration.mongo.repository import ImageUploadRepository
from chatbot.models.runtime_context import GraphRuntimeContext
from langgraph.runtime import Runtime
from chatbot.state import ChatState, ChatStateUpdate

async def retrieval_node(state: ChatState, *, runtime: Runtime[GraphRuntimeContext]) -> ChatStateUpdate:

    retrieval_plan = state["retrieval_plan"]

    strategy = retrieval_plan["strategy"]

    if strategy == "none":
        print("Retrieval Strategy = None, skipping retrieval")
        return {}

    filters = retrieval_plan["filters"]

    mongo_results = await ImageUploadRepository.find_by_username_and_filters(username=runtime.context["username"], collection=runtime.context["image_mongo_collection"], filters=filters)

    clothing_parts, retrieved_items = extract_retrieved_items(mongo_results)

    source_retrieval_id = retrieval_plan["source_retrieval_id"]

    current_retrieved_items = []

    retrieval_history = state["retrieval_history"]
    for item in retrieval_history:
        if item["retrieval_id"] == source_retrieval_id:
            current_retrieved_items = item["retrieved_items"]
            break

    if source_retrieval_id is not None and not current_retrieved_items:
        print("[Retrieval Node] Source Retrieval ID was non-null but couldn't find a corresponding retrieved item")
        raise RuntimeError("Source Retrieval ID was non-null but couldn't find a corresponding retrieved item")

    merged_retrieved_items = merge_retrieved_items(retrieved_items, current_retrieved_items)

    retrieval_id = str(uuid.uuid7())
    timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    user_query = extract_last_user_query(state["messages"]) or ""

    retrieval_history_item: RetrievalHistory = {
        "retrieved_items": merged_retrieved_items,
        "source_retrieval_id": source_retrieval_id,
        "strategy": strategy,
        "timestamp": timestamp,
        "retrieval_id": retrieval_id,
        "query": user_query
    }

    return {
        "segregated_clothing_parts": clothing_parts,
        "retrieved_items": merged_retrieved_items,
        "retrieval_history": [retrieval_history_item]
    }

def extract_retrieved_items(mongo_results) -> tuple[SegregatedClothingParts, list[RetrievalItem]]:
    retrieved_items: list[RetrievalItem] = []
    segregated_clothing_parts: SegregatedClothingParts = {
        "topwears": [],
        "bottomwears": [],
        "accessories": [],
    }
    for item in mongo_results:
        id = str(item.get("_id"))

        top = item.get("top", "")
        bottom = item.get("bottom", "")
        accessories = item.get("accessories", "")

        if top:
            segregated_clothing_parts["topwears"].append({"id": str(uuid.uuid7()), "source_document_id": id, "description": top})
        if bottom:
            segregated_clothing_parts["bottomwears"].append({"id": str(uuid.uuid7()), "source_document_id": id, "description": bottom})
        if accessories:
            segregated_clothing_parts["accessories"].append({"id": str(uuid.uuid7()), "source_document_id": id, "description": accessories})

        description = str(top + " " + bottom + " " + accessories).strip().rstrip()
        retrieved_items.append({"id": id, "description": description})
    return segregated_clothing_parts, retrieved_items

def merge_retrieved_items(mongo_retrieved_items: list[RetrievalItem], current_retrieved_items: list[RetrievalItem]) -> list[RetrievalItem]:

    merged_retrieved_items = current_retrieved_items.copy()

    current_retrieval_ids: set[str] = set()
    for item in current_retrieved_items:
        current_retrieval_ids.add(item["id"])

    for item in mongo_retrieved_items:
        if item["id"] not in current_retrieval_ids:
            merged_retrieved_items.append(item)

    return merged_retrieved_items

def extract_last_user_query(messages: list[AnyMessage]) -> str | None:
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            return str(message.content)
    return None
