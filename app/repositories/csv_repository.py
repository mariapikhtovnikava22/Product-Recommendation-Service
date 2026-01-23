from pathlib import Path
from typing import List

from pandas import DataFrame, read_csv

from app.models.product_rec import UserAggregatedInterest
from main import AppConfig


class CSVRepository:
    def __init__(self, path: str = AppConfig.CSV_PATH) -> None:
        self.path = Path(path)

    def _read_csv(self) -> DataFrame:
        df = read_csv(self.path)
        if "Unnamed: 0" in df.columns:
            df = df.drop(columns=["Unnamed: 0"])
        return df

    def load_all(self) -> DataFrame:
        df = self._read_csv()
        return df

    def get_user_events(self, uid: int) -> DataFrame:
        df = self._read_csv()
        user_df = df[df["uid"] == uid]
        if user_df.empty:
            return df
        return user_df

    def group_by(self, df: DataFrame, by: List[str], agg_field: str, as_index: bool = False) -> DataFrame:
        grouped = df.groupby(by, as_index=as_index)[agg_field].sum().reset_index()
        return grouped

    def sort_by_many_fields(self, df: DataFrame, sort_fields: List[str], ascending: List[bool]) -> DataFrame:
        df = df.sort_values(by=sort_fields, ascending=ascending)
        return df

    def get_pydantic_model(self, df: DataFrame) -> List[UserAggregatedInterest]:
        return [to_model(row) for row in df.to_dict(orient="records")]


def to_model(row: dict) -> UserAggregatedInterest:
    return UserAggregatedInterest(pid=int(row["pid"]), brand=row["brand"], interest=row["interest"])
