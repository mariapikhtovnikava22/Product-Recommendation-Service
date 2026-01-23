from app.repositories.csv_repository import CSVRepository
from app.services.processing_service import ProcessingService


class ProductRecService(ProcessingService):

    def get_recommendations(self, uid: int) -> list[int]:
        user_events = self.repo.get_user_events(uid)

        if not user_events:
            return self.recommend_for_new_user()

        return self.recommend_top_items_for_user(user_events)


def get_product_rec_service() -> ProductRecService:
    repo = CSVRepository()
    return ProductRecService(repo)
