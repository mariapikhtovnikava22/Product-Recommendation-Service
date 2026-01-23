from unittest.mock import Mock

import pandas as pd
import pytest

from app.models.product_rec import UserAggregatedInterest
from app.services.product_rec_service import ProductRecService


class TestProductRecService:

    @pytest.fixture
    def service(self):
        repo = Mock()
        service = ProductRecService(repo)
        service.top_n = 3
        service.max_brand_count = 2
        service.click_cost = 1
        service.cart_cost = 1
        service.purchase_cost = 5

        service._compute_interest_for_user = lambda df: df.assign(interest=1)  # type: ignore
        return service

    def test_recommend_with_history(self, service):
        df = pd.DataFrame(
            [
                {"uid": 100, "pid": 1, "brand": "A", "click": 1, "add_to_cart": 0, "purchase": 0},
                {"uid": 100, "pid": 2, "brand": "A", "click": 0, "add_to_cart": 2, "purchase": 0},
                {"uid": 100, "pid": 3, "brand": "B", "click": 0, "add_to_cart": 0, "purchase": 1},
                {"uid": 100, "pid": 4, "brand": "C", "click": 2, "add_to_cart": 1, "purchase": 0},
            ]
        )
        service.repo.get_user_events.return_value = df

        service.repo.group_by.side_effect = lambda df, by, agg_field, as_index: df
        service.repo.sort_by_many_fields.side_effect = lambda df, sort_fields, ascending: df
        service.repo.get_pydantic_model.side_effect = lambda df: [
            UserAggregatedInterest(pid=row["pid"], brand=row["brand"], interest=1) for _, row in df.iterrows()
        ]

        recommendations = service.get_recommendations(100)

        assert isinstance(recommendations, list)
        assert len(recommendations) <= service.top_n

    def test_limit_by_brand(self, service):
        user_data = [
            UserAggregatedInterest(pid=1, brand="A", interest=10),
            UserAggregatedInterest(pid=2, brand="A", interest=9),
            UserAggregatedInterest(pid=3, brand="A", interest=8),
            UserAggregatedInterest(pid=4, brand="B", interest=7),
            UserAggregatedInterest(pid=5, brand="B", interest=6),
            UserAggregatedInterest(pid=6, brand="C", interest=5),
        ]
        result = service._limit_by_brand(user_data)
        assert isinstance(result, list)
        assert all(isinstance(pid, int) for pid in result)
        assert len(result) <= service.top_n

        brand_counts = {}  # type: ignore
        for pid in result:
            brand = next(u.brand for u in user_data if u.pid == pid)
            brand_counts[brand] = brand_counts.get(brand, 0) + 1

        assert all(count <= service.max_brand_count for count in brand_counts.values())

    def test_recommend_new_user_top_items(self, service):

        service.repo.get_user_events.return_value = pd.DataFrame(
            columns=["uid", "pid", "brand", "click", "add_to_cart", "purchase", "date"]
        )

        top_items_df = pd.DataFrame(
            [
                {
                    "uid": None,
                    "pid": 10,
                    "brand": "X",
                    "click": 50,
                    "add_to_cart": 20,
                    "purchase": 5,
                    "date": "2026-01-01",
                },
                {
                    "uid": None,
                    "pid": 11,
                    "brand": "Y",
                    "click": 40,
                    "add_to_cart": 10,
                    "purchase": 2,
                    "date": "2026-01-02",
                },
                {
                    "uid": None,
                    "pid": 12,
                    "brand": "X",
                    "click": 30,
                    "add_to_cart": 15,
                    "purchase": 3,
                    "date": "2026-01-03",
                },
                {
                    "uid": None,
                    "pid": 13,
                    "brand": "Z",
                    "click": 20,
                    "add_to_cart": 5,
                    "purchase": 0,
                    "date": "2026-01-04",
                },
            ]
        )

        service.repo.sort_by_many_fields.side_effect = lambda df, sort_fields, ascending: top_items_df
        service.repo.get_pydantic_model.side_effect = lambda df: [
            UserAggregatedInterest(
                pid=row["pid"],
                brand=row["brand"],
                interest=row["click"] * service.click_cost
                + row["add_to_cart"] * service.cart_cost
                + row["purchase"] * service.purchase_cost,
            )
            for _, row in df.iterrows()
        ]

        recommendations = service.get_recommendations(999)

        assert isinstance(recommendations, list)
        assert len(recommendations) <= service.top_n

        pid_to_interest = {u.pid: u.interest for u in service.repo.get_pydantic_model(top_items_df)}
        for i in range(1, len(recommendations)):
            assert pid_to_interest[recommendations[i]] <= pid_to_interest[recommendations[i - 1]]
