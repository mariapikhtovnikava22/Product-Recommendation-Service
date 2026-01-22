from datetime import date

from pydantic import BaseModel, Field


class UserAction(BaseModel):
    uid: int = Field(..., description="Уникальный идентификатор пользователя")
    pid: int = Field(..., description="Уникальный идентификатор товара")
    brand: str = Field(..., description="Название бренда/производителя товара")
    date: date = Field(..., description="Дата события (клик, добавление в корзину или покупка)")
    click: int = Field(..., description="Количество кликов пользователя по товару")
    add_to_cart: int = Field(..., description="Количество раз, когда пользователь добавил товар в корзину")
    purchase: int = Field(..., description="Количество покупок товара пользователем")
