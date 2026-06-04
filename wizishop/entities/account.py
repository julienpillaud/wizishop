from pydantic import BaseModel, Field, computed_field


class Account(BaseModel):
    account_id: int
    shop_id: int = Field(alias="default_shop_id")
    token: str

    @computed_field
    @property
    def headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}
