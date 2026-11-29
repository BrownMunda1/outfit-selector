import os
from typing import Callable

from fastapi import Depends
from fastapi.requests import Request
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.asynchronous.collection import AsyncCollection

from common.constants import IMAGE_COLLECTION_NAME

def get_db(request: Request) -> AsyncDatabase:
    return request.app.state.mongo_db

async def get_collection(collection_name: str) -> Callable:
    async def _dependency(db: AsyncDatabase = Depends(get_db)) -> AsyncCollection:
        return await db.get_collection(name=collection_name)
    return _dependency
