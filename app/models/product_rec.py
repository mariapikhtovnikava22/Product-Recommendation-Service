from typing import Optional

from pydantic import BaseModel, Field


class UserAggregatedInterest(BaseModel):
    pid: int = Field(..., description="Уникальный идентификатор товара")
    brand: str = Field(..., description="Название бренда/производителя товара")
    interest: Optional[float] = Field(None, description="Показатель интереса пользователя к товару")
