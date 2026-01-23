import datetime
from typing import Optional

from pydantic import BaseModel, Field


class User(BaseModel):
    uid: int = Field(..., description="Уникальный идентификатор пользователя")


class UserAggregatedInterest(User):
    pid: int = Field(..., description="Уникальный идентификатор товара")
    brand: str = Field(..., description="Название бренда/производителя товара")
    interest: Optional[float] = Field(None, description="Показатель интереса пользователя к товару")


class UserAction(UserAggregatedInterest):
    date: datetime.date = Field(..., description="Дата события (клик, добавление в корзину или покупка)")
    click: int = Field(..., description="Количество кликов пользователя по товару")
    add_to_cart: int = Field(..., description="Количество раз, когда пользователь добавил товар в корзину")
    purchase: int = Field(..., description="Количество покупок товара пользователем")
