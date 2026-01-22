from typing import List

from fastapi import APIRouter

from .api.product_rec.views import router


all_routers: List[APIRouter] = [router]
