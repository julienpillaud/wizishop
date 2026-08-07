import httpx2
from pydantic import BaseModel


class WiziShopResponse(BaseModel):
    status_code: httpx2.codes
    content: str
