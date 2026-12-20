import typing

from wizishop.entities.sku import Sku, UpdateStockMethod
from wizishop.mixin import ClientMixin

if typing.TYPE_CHECKING:
    from wizishop.synchronous.base import WiziShopClient


class SkusResource(ClientMixin):
    def __init__(self, client: WiziShopClient) -> None:
        self.client = client
        self.base_url = f"{self.BASE_URL}/shops/{client.account.shop_id}/skus"

    def update_stock(
        self,
        sku: str,
        stock: int,
        method: UpdateStockMethod = UpdateStockMethod.REPLACE,
    ) -> Sku:
        response = self.client.request(
            "PUT",
            f"{self.base_url}/{sku}",
            json={"method": method, "stock": stock},
        )
        return self._handle_validation(response, response_model=Sku)
