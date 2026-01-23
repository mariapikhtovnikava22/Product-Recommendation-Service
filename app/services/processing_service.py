from typing import List

import numpy as np
from pandas import DataFrame

from app.models.product_rec import UserAggregatedInterest
from app.repositories.csv_repository import CSVRepository


class ProcessingService:

    def __init__(self, repo: CSVRepository) -> None:
        self.repo = repo
        self.click_cost = 1.0
        self.cart_cost = 5.0
        self.purchase_cost = 10.0
        self.top_n = 5
        self.max_brand_count = 2
        self.recent_events_limit = 200

    def _compute_interest(self, df: DataFrame) -> DataFrame:
        df["interest"] = (
            self.click_cost * np.log1p(df["click"])
            + self.cart_cost * np.log1p(df["add_to_cart"])
            + self.purchase_cost * np.log1p(df["purchase"])
        )
        return df

    def _compute_interest_for_user(self, df: DataFrame) -> DataFrame:
        base_interest = self.click_cost * np.log1p(df["click"]) + self.cart_cost * np.log1p(df["add_to_cart"])
        df["interest"] = np.where(df["purchase"] > 0, 0, base_interest)
        return df

    def _limit_by_brand(self, user_data: List[UserAggregatedInterest]) -> List[int]:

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

    def recommend_for_new_user(self, df: DataFrame) -> list[int]:
        df = self._compute_interest(df)
        df = self.repo.sort_by(df, sort_field="date", ascending=False)
        df = df.head(self.recent_events_limit)
        df = self.repo.sort_by(df, sort_field="interest", ascending=False)
        data = self.repo.get_pydantic_model(df)
        return self._limit_by_brand(data)

    def recommend_top_items_for_user(self, df: DataFrame) -> list[int]:
        df = self._compute_interest_for_user(df)
        df = df[df["interest"] > 0]

        grouped = self.repo.group_by(df, by=["pid", "brand"], agg_field="interest", as_index=False)
        sorted_grouped = self.repo.sort_by(grouped, sort_field="interest", ascending=False)
        data = self.repo.get_pydantic_model(sorted_grouped)
        return self._limit_by_brand(data)
