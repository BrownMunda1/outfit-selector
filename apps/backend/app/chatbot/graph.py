from typing import Literal
from chatbot.models.runtime_context import GraphRuntimeContext
from langgraph.graph import StateGraph, END
from langgraph.types import Checkpointer

from chatbot.state import ChatState
from chatbot.nodes import query_understander_node, retrieval_node, recommendation_node, validate_recommendation_node, final_response_node

class ChatbotGraph:

    QUERY_UNDERSTANDER_NODE = "query_understander"
    RETRIEVAL_NODE = "retrieval"
    RECOMMENATION_GENERATOR_NODE = "recommendation_generator"
    RECOMMENDATION_VALIDATOR_NODE = "recommendation_validator"
    FINAL_RESPONSE_NODE = "final_response"

    def __init__(self, checkpointer: Checkpointer):
        graph = StateGraph(state_schema=ChatState, context_schema=GraphRuntimeContext) # Error due to pyrefly will come

        graph.add_node(self.QUERY_UNDERSTANDER_NODE, query_understander_node)
        graph.add_node(self.RETRIEVAL_NODE, retrieval_node)
        graph.add_node(self.RECOMMENATION_GENERATOR_NODE, recommendation_node)
        graph.add_node(self.RECOMMENDATION_VALIDATOR_NODE, validate_recommendation_node)
        graph.add_node(self.FINAL_RESPONSE_NODE, final_response_node)

        graph.set_entry_point(self.QUERY_UNDERSTANDER_NODE)
        graph.add_edge(self.QUERY_UNDERSTANDER_NODE, self.RETRIEVAL_NODE)
        graph.add_edge(self.RETRIEVAL_NODE, self.RECOMMENATION_GENERATOR_NODE)
        graph.add_edge(self.RECOMMENATION_GENERATOR_NODE, self.RECOMMENDATION_VALIDATOR_NODE)
        graph.add_conditional_edges(self.RECOMMENDATION_VALIDATOR_NODE, self.route_after_validation)
        graph.add_edge(self.FINAL_RESPONSE_NODE, END)

        self.compiled_graph = graph.compile(checkpointer=checkpointer)

    @classmethod
    def route_after_validation(cls, state: ChatState) -> Literal["recommendation_generator", "final_response"]:
        validation_reason = state["validation_result"].reason

        if validation_reason == "success" or validation_reason == "retries_exceeded":
            return "final_response"

        return "recommendation_generator"
