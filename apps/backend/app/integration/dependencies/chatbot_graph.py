import os

from fastapi.requests import Request
from langgraph.graph.state import CompiledStateGraph


async def get_chatbot_graph(request: Request) -> CompiledStateGraph:
    return request.app.state.chatbot_graph.compiled_graph
