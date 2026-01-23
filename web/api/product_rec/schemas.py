from typing import List

from pydantic import BaseModel, Field


class RecommendationResponse(BaseModel):
    uid: int = Field(..., description="User ID")
    products: List[int] = Field(..., description="Recommended product IDs")
