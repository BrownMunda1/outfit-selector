from typing import Any
from pydantic import BaseModel
import os

from langchain_ollama import ChatOllama
from langchain.chat_models import init_chat_model

class LLM:

    is_local = os.getenv("ENV_PROFILE", "")
    if is_local.lower()=="true":
        llm = ChatOllama(model="gemma3:4b")
    else:
        llm = init_chat_model("openai:gpt-4.1")

    @classmethod
    def invoke(cls, prompt_value: Any, structured_output_class: type[BaseModel] | None = None):
        try:
            if structured_output_class is not None:
                llm = cls.llm.with_structured_output(structured_output_class)
            else:
                llm = cls.llm
            response = llm.invoke(prompt_value)
            return response
        except Exception as e:
            raise Exception(f"Error in LLM Call") from e
