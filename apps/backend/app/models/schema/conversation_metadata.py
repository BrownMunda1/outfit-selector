from datetime import datetime
from zoneinfo import ZoneInfo
from bson import ObjectId
from pydantic import BaseModel, ConfigDict, Field

class ConversationMetadata(BaseModel):

    user_id: ObjectId = Field(
        description="The unique user ID associated with the user",
        alias="userId"
    )

    conversation_thread_id: str = Field(
        description="The unique identifier of the conversation (thread ID). String in a UUID format",
        alias="conversationThreadId"
    )

    created_date_time: datetime = Field(
        description="The timestamp at which the conversation was started",
        alias="createdDateTime",
        default_factory=lambda: datetime.now(ZoneInfo("Asia/Kolkata"))
    )

    updated_date_time: datetime = Field(
        description="The timestamp at which the conversation was last updated",
        alias="updatedDateTime",
        default_factory=lambda: datetime.now(ZoneInfo("Asia/Kolkata"))
    )

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True
    )
