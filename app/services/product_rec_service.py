import logging

from app.repositories.csv_repository import CSVRepository
from app.services.processing_service import ProcessingService


logger = logging.getLogger(__name__)


class ProductRecService(ProcessingService):

    def get_recommendations(self, uid: int) -> list[int]:
        data = self.repo.get_user_events(uid)
        if data.empty:
            return self.recommend_for_new_user(data)
        return self.recommend_top_items_for_user(data)


def get_product_rec_service() -> ProductRecService:
    repo = CSVRepository()
    return ProductRecService(repo)
