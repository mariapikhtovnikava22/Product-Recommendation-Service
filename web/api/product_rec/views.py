from fastapi import APIRouter, Depends, Query

from app.services.product_rec_service import ProductRecService, get_product_rec_service
from web.api.product_rec.schemas import RecommendationResponse


router = APIRouter(tags=["Recommendations"])


@router.get("/recommendations", response_model=RecommendationResponse)
def get_recommendations(
    user_id: int = Query(..., description="User ID"),
    service: ProductRecService = Depends(get_product_rec_service),
) -> RecommendationResponse:

    products = service.get_recommendations(user_id)
    return RecommendationResponse(uid=user_id, products=products)
