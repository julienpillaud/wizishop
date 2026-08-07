import asyncio
from typing import cast

import httpx2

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


class AsyncWiziShopClient(ClientMixin):
    def __init__(
        self,
        username: str,
        password: str,
        http_client: httpx2.AsyncClient,
        max_concurrency: int = 100,
    ) -> None:
        self._http_client = http_client
        self._semaphore = asyncio.Semaphore(max_concurrency)
        self.account = self._get_account(username=username, password=password)
        self.headers = {"Authorization": f"Bearer {self.account.token}"}

    async def request(
        self,
        method: str,
        url: str,
        *,
        params: QueryParams | None = None,
        json: JsonValue | None = None,
    ) -> JsonValue:
        async with self._semaphore:
            with self._handle_response():
                response = await self._http_client.request(
                    method,
                    url,
                    params=params,
                    json=json,
                    headers=self.headers,
                )
                response.raise_for_status()
                return cast(JsonValue, response.json())

    async def get_products(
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
        response = await self.request(
            method="GET",
            url=f"{self.BASE_URL}/shops/{self.account.shop_id}/products",
            params=params,
        )
        return self._handle_validation(response, response_model=ProductResponse)

    async def update_sku_stock(
        self,
        sku: str,
        stock: int,
        method: UpdateStockMethod = "replace",
    ) -> WiziShopResponse:
        response = await self.request(
            method="PUT",
            url=f"{self.BASE_URL}/shops/{self.account.shop_id}/skus/{sku}",
            json={"method": method, "stock": stock},
        )
        return self._handle_validation(response, response_model=WiziShopResponse)
