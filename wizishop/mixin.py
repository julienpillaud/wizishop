from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import httpx
from httpx import HTTPStatusError
from pydantic import TypeAdapter, ValidationError

from wizishop.entities.account import Account
from wizishop.entities.product import (
    DEFAULT_PAGINATION_LIMIT,
    ProductStatus,
    SortableField,
)
from wizishop.exceptions import WiziShopAPIError, WiziShopError
from wizishop.types import JsonValue


class ClientMixin:
    BASE_URL = "https://api.wizishop.com/v3"

    def _get_account(self, username: str, password: str) -> Account:
        with httpx.Client(timeout=3) as client:
            with self._handle_response():
                response = client.post(
                    f"{self.BASE_URL}/auth/login",
                    json={"username": username, "password": password},
                )
                response.raise_for_status()
                result = response.json()

        return self._handle_validation(result, response_model=Account)

    @contextmanager
    def _handle_response(self) -> Iterator[None]:
        try:
            yield
        except HTTPStatusError as error:
            raise WiziShopAPIError(error.response.text) from error
        except Exception as error:
            raise WiziShopError(str(error)) from error

    @staticmethod
    def _handle_validation[T](value: JsonValue, /, response_model: type[T]) -> T:
        try:
            adapter = TypeAdapter(response_model)
            return adapter.validate_python(value)
        except ValidationError as error:
            raise WiziShopAPIError(str(error)) from error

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
