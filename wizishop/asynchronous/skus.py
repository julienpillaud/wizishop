import typing

from wizishop.entities.sku import Sku, UpdateStockMethod
from wizishop.mixin import ClientMixin

if typing.TYPE_CHECKING:
    from wizishop.asynchronous.base import AsyncWiziShopClient


class AsyncSkusResource(ClientMixin):
    def __init__(self, client: AsyncWiziShopClient) -> None:
        self.client = client
        self.base_url = f"{self.BASE_URL}/shops/{client.account.shop_id}/skus"

    async def update_stock(
        self,
        sku: str,
        stock: int,
        method: UpdateStockMethod = UpdateStockMethod.REPLACE,
    ) -> Sku:
        response = await self.client.request(
            "PUT",
            f"{self.base_url}/{sku}",
            json={"method": method, "stock": stock},
        )
        return self._handle_validation(response, response_model=Sku)
