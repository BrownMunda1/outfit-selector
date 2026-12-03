import os

from langchain_ollama import ChatOllama
from langchain.chat_models import init_chat_model

from models.schema import ImageUpload

class LLM:
    def __init__(self, chat: bool = False):
        self.chat = chat
        is_local = os.getenv("ENV_PROFILE")
        if is_local.lower()=="true":
            self.llm = ChatOllama(model="gemma3:4b")
        else:
            self.llm = init_chat_model("openai:gpt-4.1")
        if not self.chat:
            self.llm = self.llm.with_structured_output(ImageUpload)
        pass

    def invoke(self, messages: list[dict]):
        try:
            response = self.llm.invoke(messages)
            return response
        except Exception as e:
            raise Exception(f"Error in LLM Call: {e}")
