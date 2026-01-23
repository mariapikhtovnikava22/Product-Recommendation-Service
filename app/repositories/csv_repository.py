from datetime import datetime
from pathlib import Path
from typing import List

from pandas import DataFrame, read_csv

from app.models.product_rec import UserAction, UserAggregatedInterest
from main import AppConfig


class CSVRepository:
    def __init__(self, path: str = AppConfig.CSV_PATH) -> None:
        self.path = Path(path)

    def _remove_first_column(self) -> None:
        df = read_csv(self.path)
        if "Unnamed: 0" in df.columns:
            df = df.drop(columns=["Unnamed: 0"])
            df.to_csv(self.path, index=False)

    def load_all(self) -> List[UserAction]:
        self._remove_first_column()
        df = read_csv(self.path)
        return [to_model_all_fileds(row) for _, row in df.iterrows()]

    def get_user_events(self, uid: int) -> List[UserAction]:
        all_data = self.load_all()
        return [row for row in all_data if row.uid == uid]

    def group_by(
        self, data: List[UserAction], by: List[str], agg_field: str, as_index: bool = False
    ) -> List[UserAggregatedInterest]:
        df = DataFrame([d.model_dump() for d in data])
        grouped = df.groupby(by, as_index=as_index)[agg_field].sum().reset_index()
        return [to_model(row) for _, row in grouped.iterrows()]

    def sort_by(self, data: List[UserAction], sort_field: str, ascending: bool = False) -> List[UserAggregatedInterest]:
        df = DataFrame([d.model_dump() for d in data])
        df = df.sort_values(sort_field, ascending=ascending)
        return [to_model(row) for _, row in df.iterrows()]

    def sort_by_many_fields(
        self, data: List[UserAction], sort_fields: List[str], ascending: List[bool]
    ) -> List[UserAggregatedInterest]:
        df = DataFrame([d.model_dump() for d in data])
        df = df.sort_values(by=sort_fields, ascending=ascending)
        return [to_model(row) for _, row in df.iterrows()]


def to_model_all_fileds(row: dict) -> UserAction:
    return UserAction(
        uid=int(row["uid"]),
        pid=int(row["pid"]),
        brand=row["brand"],
        date=datetime.strptime(row["date"], "%Y-%m-%d").date() if isinstance(row["date"], str) else row["date"],
        click=int(row["click"]),
        add_to_cart=int(row["add_to_cart"]),
        purchase=int(row["purchase"]),
    )


def to_model(row: dict) -> UserAggregatedInterest:
    return UserAggregatedInterest(pid=int(row["pid"]), brand=row["brand"], interest=row["interest"])
