from typing import Literal
from pydantic import BaseModel

class ValidationResult(BaseModel):
    requested_outfit_count: int # number of requested outfit recommendations
    validated_outfit_count: int # number of accepted outfit recommendations
    reason: Literal["success", "duplicate_recommendations", "insufficient_combinations", "retries_exceeded"]
