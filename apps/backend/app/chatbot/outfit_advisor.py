import os
import json
from uuid import uuid4

from bson import ObjectId
from fastapi import HTTPException
from langchain.messages import AIMessageChunk, HumanMessage
from langchain_core.messages import SystemMessage
from langgraph.graph.state import CompiledStateGraph
from pymongo.asynchronous.collection import AsyncCollection

from integration.mongo.repository import ConversationMetadataRepository, GenericRepository
from models.schema.conversation_metadata import ConversationMetadata

class ChatbotOrchestrator:

    def __init__(self, user_info: dict, image_mongo_collection: AsyncCollection, conversation_metadata_mongo_collection: AsyncCollection, graph: CompiledStateGraph):
        self.user_info = user_info
        self.graph = graph
        self.image_mongo_collection = image_mongo_collection
        self.conversation_metadata_mongo_collection = conversation_metadata_mongo_collection

    async def invoke(self, user_query: str, chat_thread_id: str | None):

        if chat_thread_id is None:

            new_chat_thread_id = await self.generate_chat_id()
            chat_config = {"configurable": {"thread_id": new_chat_thread_id}}
            # system_message = await self.get_system_message()

            events = self.graph.astream_events(
                {"messages": [HumanMessage(content=user_query)]},
                version="v2",
                config=chat_config,
                context={
                    "username": self.user_info.get("username"),
                    "image_mongo_collection": self.image_mongo_collection
                },
            )

            yield f"data: {json.dumps(
                {
                    "type": "checkpoint",
                    "chat_thread_id": new_chat_thread_id
                }
            )}\n\n"

        else:
            thread_id_exists: bool = await self.verify_chat_thread_id(thread_id=chat_thread_id)

            if not thread_id_exists:
                raise HTTPException(
                    status_code=403, detail="This thread ID doesn't belong to this user"
                )

            chat_config = {"configurable": {"thread_id": chat_thread_id}}
            events = self.graph.astream_events(
                {"messages": [HumanMessage(content=user_query)]},
                version="v2",
                config=chat_config,
                context={
                    "username": self.user_info.get("username"),
                    "image_mongo_collection": self.image_mongo_collection
                },
            )

        async for chunk in events:
            kind = chunk["event"]

            if kind == "on_chat_model_stream":
                chunk_message: AIMessageChunk = chunk["data"]["chunk"]
                content = chunk_message.content

                ## SSE Format for FastAPI to Frontend communication
                if content:
                    yield f"data: {json.dumps(
                        {
                            "type": "content",
                            "content": content
                        }
                    )}\n\n"

    async def generate_chat_id(self) -> str: # TODO: Create ID and then save to mongo too. idempotent
        thread_id = str(uuid4())
        metadata = ConversationMetadata(userId=ObjectId(self.user_info.get("id")), conversationThreadId=thread_id)
        result = await ConversationMetadataRepository.insert_one(collection=self.conversation_metadata_mongo_collection, data=metadata)
        return thread_id

    async def verify_chat_thread_id(self, thread_id: str) -> bool:
        metadata = await ConversationMetadataRepository.find_by_user_id_and_thread_id(collection=self.conversation_metadata_mongo_collection, user_id=ObjectId(self.user_info.get("id")), thread_id=thread_id)
        return metadata is not None
