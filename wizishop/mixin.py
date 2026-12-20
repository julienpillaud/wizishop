from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

import httpx2
from pydantic import JsonValue, TypeAdapter, ValidationError

from wizishop.entities.product import (
    DEFAULT_PAGINATION_LIMIT,
    ProductStatus,
    ProductUpdate,
    SortableField,
)
from wizishop.exceptions import (
    WiziShopRejectedError,
    WiziShopUnavailableError,
    WiziShopUnexpectedResponseError,
)


class ClientMixin:
    BASE_URL = "https://api.wizishop.com/v3"

    @staticmethod
    @contextmanager
    def _handle_response() -> Generator[None]:
        try:
            yield
        except httpx2.HTTPStatusError as error:
            response = error.response
            if response.status_code >= httpx2.codes.INTERNAL_SERVER_ERROR:
                raise WiziShopUnavailableError(
                    f"HTTP Error {response.status_code}"
                ) from error
            raise WiziShopRejectedError(
                status_code=response.status_code,
                response=response.text,
            ) from error
        except httpx2.HTTPError as error:
            raise WiziShopUnavailableError(str(error)) from error

    @staticmethod
    def _handle_validation[T](value: JsonValue, /, response_model: type[T]) -> T:
        try:
            adapter = TypeAdapter(response_model)
            return adapter.validate_python(value)
        except ValidationError as error:
            raise WiziShopUnexpectedResponseError(str(error)) from error

    @staticmethod
    def _build_params(
        limit: int = DEFAULT_PAGINATION_LIMIT,
        page: int = 1,
        status: ProductStatus | None = None,
        sku: str | None = None,
        sort: SortableField | None = None,
    ) -> dict[str, Any]:
        params = {
            "limit": limit,
            "page": page,
            "status": status,
            "sku": sku,
            "sort": sort,
        }
        return {key: value for key, value in params.items() if value is not None}

    @staticmethod
    def _build_update_body(
        product: dict[str, JsonValue],
        data: ProductUpdate,
    ) -> dict[str, JsonValue]:
        body = {key: value for key, value in product.items() if key != "id"}
        advanced_option = product["product_advanced_option"]
        if isinstance(advanced_option, dict):
            body["product_advanced_option"] = {
                key: value
                for key, value in advanced_option.items()
                if key != "scheduled"
            }
        body |= data.model_dump(exclude_none=True)
        return body
