from chatbot.models.retrieval_state import Clothing
from pydantic import BaseModel, Field

class RecommendationStructuredOutput(BaseModel):

    recommendations: list[RecommendationItemDetail]

class RecommendationItemDetail(BaseModel):
    topwear: Clothing = Field(
        description="The details of the topwear of the outfit"
    )
    bottomwear: Clothing = Field(
        description="The details of the bottomwear of the outfit"
    )
    accessories: list[Clothing] = Field(
        description="The list of accessories which would suit the outfit"
    )
