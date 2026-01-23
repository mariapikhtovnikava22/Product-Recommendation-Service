from typing import List

import numpy as np

from app.models.product_rec import UserAction
from app.repositories.csv_repository import CSVRepository


class ProcessingService:

    def __init__(self, repo: CSVRepository) -> None:
        self.repo = repo
        self.click_cost = 1.0
        self.cart_cost = 5.0
        self.purchase_cost = 10.0
        self.top_n = 5
        self.max_brand_count = 2

    def _compute_interest_for_user(self, user_data: List[UserAction]) -> List[UserAction]:
        for user_action in user_data:
            user_action.interest = (
                self.click_cost * np.log1p(user_action.click) + self.cart_cost * np.log1p(user_action.add_to_cart)
            ) * (0 if user_action.purchase > 0 else 1)
        return user_data

    def _compute_interest(self, user_data: List[UserAction]) -> List[UserAction]:
        for user_action in user_data:
            user_action.interest = (
                self.click_cost * np.log1p(user_action.click)
                + self.cart_cost * np.log1p(user_action.add_to_cart)
                + self.purchase_cost * np.log1p(user_action.purchase)
            )
        return user_data

    def _limit_by_brand(self, user_data: List[UserAction]) -> List[int]:

        recommendations = []
        brand_count: dict[str, int] = {}

        for user_action in user_data:
            brand = user_action.brand
            pid = user_action.pid

            if (brand_count.get(brand) or 0) < self.max_brand_count:
                recommendations.append(pid)
                brand_count[brand] = brand_count.get(brand, 0) + 1

            if len(recommendations) == self.top_n:
                break

        return recommendations

    def recommend_for_new_user(self) -> list[int]:
        user_data = self.repo.load_all()
        user_data = self._compute_interest(user_data)
        user_data = self.repo.sort_by_many_fields(user_data, sort_fields=["date", "interest"], ascending=[False, False])
        return self._limit_by_brand(user_data)

    def recommend_top_items_for_user(self, user_data: List[UserAction]) -> list[int]:
        user_data = self._compute_interest_for_user(user_data)

        user_data = [x for x in user_data if x.interest > 0]  # type: ignore[operator]

        grouped = self.repo.group_by(user_data, by=["pid", "brand"], agg_field="interest", as_index=False)

        sorted_grouped = self.repo.sort_by_many_fields(grouped, sort_fields=["interest"], ascending=[False])
        return self._limit_by_brand(sorted_grouped)
