from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Checkpointer

from chatbot.state import ChatState
from utils.llm import LLM

class ChatbotGraph:

    MODEL_NODE = "model"

    def __init__(self, checkpointer: Checkpointer):
        graph = StateGraph(ChatState)
        graph.add_node(self.MODEL_NODE, self.model)
        graph.add_edge(START, self.MODEL_NODE)
        graph.add_edge(self.MODEL_NODE, END)
        self.compiled_graph = graph.compile(checkpointer=checkpointer)

    async def model(self, state: ChatState):

        response = LLM(chat=True).invoke(state["messages"])
        return {
            "messages": response
        }
