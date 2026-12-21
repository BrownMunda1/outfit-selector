from pymongo.asynchronous.collection import AsyncCollection
from typing import TypedDict

class GraphRuntimeContext(TypedDict):
    username: str
    image_mongo_collection: AsyncCollection
