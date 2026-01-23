from unittest.mock import MagicMock

import pytest
from pandas import DataFrame

from app.models.product_rec import UserAggregatedInterest
from app.services.processing_service import ProcessingService
from app.services.product_rec_service import ProductRecService


@pytest.fixture
def sample_df() -> DataFrame:
    data = [
        (1, 101, "A", 5, 1, 0, 5),
        (1, 102, "A", 2, 0, 1, 4),
        (1, 103, "B", 1, 0, 0, 3),
        (2, 101, "A", 3, 1, 0, 2),
        (2, 104, "B", 4, 0, 0, 1),
        (3, 105, "C", 10, 0, 1, 0),
    ]

    columns = [
        "uid",
        "pid",
        "brand",
        "click",
        "add_to_cart",
        "purchase",
        "date",
    ]

    return DataFrame(data, columns=columns)


@pytest.fixture
def mock_repo(sample_df):
    repo = MagicMock()

    repo.sort_by.side_effect = lambda df, sort_field, ascending=False: (
        df.sort_values(by=sort_field, ascending=ascending)
    )

    repo.group_by.side_effect = lambda df, by, agg_field, as_index=False: (
        df.groupby(by, as_index=as_index)[agg_field].sum()
    )

    repo.get_pydantic_model.side_effect = lambda df: [
        UserAggregatedInterest(
            pid=row.pid,
            brand=row.brand,
            interest=row.interest,
        )
        for row in df.itertuples()
    ]

    repo.get_user_events.side_effect = lambda uid: (sample_df[sample_df["uid"] == uid])

    return repo


def test_recommend_for_new_user_expected_output(mock_repo, sample_df):
    service = ProcessingService(repo=mock_repo)
    result = service.recommend_for_new_user(sample_df)
    expected_result = [105, 102, 101, 104, 103]
    assert result == expected_result


def test_recommend_for_new_user_returns_list(mock_repo, sample_df):
    service = ProcessingService(repo=mock_repo)

    result = service.recommend_for_new_user(sample_df)

    assert isinstance(result, list)
    assert len(result) <= service.top_n


def test_new_user_path_called(mock_repo):
    service = ProductRecService(repo=mock_repo)

    service.recommend_for_new_user = MagicMock(return_value=[1, 2, 3])  # type: ignore
    mock_repo.get_user_events.return_value = DataFrame()
    result = service.get_recommendations(uid=999)
    service.recommend_for_new_user.assert_called_once()

    assert result == [1, 2, 3]


def test_brand_limit_is_applied(mock_repo, sample_df):
    service = ProcessingService(repo=mock_repo)

    result = service.recommend_for_new_user(sample_df)

    pid_to_brand = sample_df.drop_duplicates("pid").set_index("pid")["brand"].to_dict()

    brand_counts = {}  # type: ignore
    for pid in result:
        brand = pid_to_brand[pid]
        brand_counts[brand] = brand_counts.get(brand, 0) + 1

    assert all(count <= service.max_brand_count for count in brand_counts.values())


def test_existing_user_top_items(mock_repo, sample_df):
    service = ProcessingService(repo=mock_repo)

    user_df = sample_df[sample_df["uid"] == 1]

    result = service.recommend_top_items_for_user(user_df)

    assert isinstance(result, list)
    assert len(result) <= service.top_n
    assert 102 not in result
    assert set(result).issubset({101, 103})
