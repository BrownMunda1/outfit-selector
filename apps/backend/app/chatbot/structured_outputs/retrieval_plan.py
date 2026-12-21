from typing import Literal
from pydantic import BaseModel, Field

class RetrievalPlanStructuredOutput(BaseModel):
    strategy: Literal["fresh", "enhance", "none"] = Field(
        description="Retrieval Strategy. fresh means completely perfoming a new retrieval, enhance means to add-on to the previous retrieval, none means that no retrieval required for the query; use active retrieved items"
    )
    source_retrieval_id: str | None = Field(
        description="The retrieval ID when a previous retrieval should be referenced for the upcoming retrieval",
        default=None
    )
    filters: RetrievalFilterSchema = Field(
        description="The filters for the upcoming retrieval, if any. Consists of lists of topwear, bottomwear and accessories",
    )
    requested_outfit_count: int = Field(
        default=3,
        description="The number of outfits requested by the user, if any"
    )

class RetrievalFilterSchema(BaseModel):
    topwear_choices: list[str] | None = Field(description="User choice of Top Wear", default=None)
    bottomwear_choices: list[str] | None = Field(description="User choice for Bottom Wear", default=None)
    accessories_choices: list[str] | None = Field(description="User choice for accessories", default=None)
