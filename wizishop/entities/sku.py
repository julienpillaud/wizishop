from enum import StrEnum

from pydantic import BaseModel


class UpdateStockMethod(StrEnum):
    REPLACE = "replace"
    INCREASE = "increase"
    DECREASE = "decrease"


class Sku(BaseModel):
    sku: str
    stock: int
