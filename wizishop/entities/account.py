from pydantic import BaseModel, Field


class Account(BaseModel):
    account_id: int
    shop_id: int = Field(alias="default_shop_id")
    token: str
