from types import TracebackType
from typing import cast

import httpx

from wizishop.entities.product import (
    DEFAULT_PAGINATION_LIMIT,
    ProductResponse,
    ProductStatus,
    SortableField,
)
from wizishop.entities.response import WiziShopResponse
from wizishop.entities.sku import UpdateStockMethod
from wizishop.mixin import ClientMixin
from wizishop.types import JsonValue, QueryParams


class WiziShopClient(ClientMixin):
    def __init__(self, username: str, password: str, timeout: int = 10) -> None:
        self.account = self._get_account(username=username, password=password)
        self._client = httpx.Client(headers=self.account.headers, timeout=timeout)

    def get_products(
        self,
        limit: int = DEFAULT_PAGINATION_LIMIT,
        page: int = 1,
        status: ProductStatus | None = None,
        sku: str | None = None,
        sort: SortableField | None = None,
    ) -> ProductResponse:
        params = self._build_params(
            limit=limit,
            page=page,
            status=status,
            sku=sku,
            sort=sort,
        )
        response = self._request(
            method="GET",
            url=f"{self.BASE_URL}/shops/{self.account.shop_id}/products",
            params=params,
        )
        return self._handle_validation(response, response_model=ProductResponse)

    def update_sku_stock(
        self,
        sku: str,
        stock: int,
        method: UpdateStockMethod = "replace",
    ) -> WiziShopResponse:
        response = self._request(
            method="PUT",
            url=f"{self.BASE_URL}/shops/{self.account.shop_id}/skus/{sku}",
            json={"method": method, "stock": stock},
        )
        return self._handle_validation(response, response_model=WiziShopResponse)

    def close(self) -> None:
        self._client.close()

    def _request(
        self,
        method: str,
        url: str,
        *,
        params: QueryParams | None = None,
        json: JsonValue | None = None,
    ) -> JsonValue:
        with self._handle_response():
            response = self._client.request(method, url, params=params, json=json)
            response.raise_for_status()
            return cast(JsonValue, response.json())

    def __enter__(self) -> WiziShopClient:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None = None,
        exc_value: BaseException | None = None,
        traceback: TracebackType | None = None,
    ) -> None:
        self.close()
