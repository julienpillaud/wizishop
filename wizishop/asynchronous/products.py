import typing

from pydantic import JsonValue

from wizishop.entities.product import (
    DEFAULT_PAGINATION_LIMIT,
    ProductCreate,
    ProductCreated,
    ProductDetail,
    ProductResponse,
    ProductStatus,
    ProductUpdate,
    ProductVisibility,
    SortableField,
)
from wizishop.mixin import ClientMixin

if typing.TYPE_CHECKING:
    from wizishop.asynchronous.base import AsyncWiziShopClient


class AsyncProductsResource(ClientMixin):
    def __init__(self, client: AsyncWiziShopClient) -> None:
        self.client = client
        self.base_url = f"{self.BASE_URL}/shops/{client.account.shop_id}/products"

    async def get_all(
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
        response = await self.client.request("GET", self.base_url, params=params)
        return self._handle_validation(response, response_model=ProductResponse)

    async def get(self, product_id: int) -> ProductDetail:
        response = await self.client.request("GET", f"{self.base_url}/{product_id}")
        return self._handle_validation(response, response_model=ProductDetail)

    async def create(self, data: ProductCreate) -> ProductCreated:
        response = await self.client.request(
            "POST",
            self.base_url,
            json=data.model_dump(exclude_none=True),
        )
        return self._handle_validation(response, response_model=ProductCreated)

    async def set_visibility(
        self,
        product_id: int,
        visibility: ProductVisibility,
    ) -> None:
        await self.client.send(
            "PUT", f"{self.base_url}/{product_id}/visibility/{visibility}"
        )

    async def update(self, product_id: int, data: ProductUpdate) -> ProductDetail:
        """Wizishop replaces the whole product: the current one is read and sent back
        with the changes, without its scheduled display status. A hidden product is
        no longer hidden afterwards."""
        url = f"{self.base_url}/{product_id}"
        response = await self.client.request("GET", url)
        product = self._handle_validation(response, response_model=dict[str, JsonValue])
        body = self._build_update_body(product, data)
        response = await self.client.request("PUT", url, json=body)
        return self._handle_validation(response, response_model=ProductDetail)
