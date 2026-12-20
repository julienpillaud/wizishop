from typing import cast

import httpx2
from pydantic import JsonValue

from wizishop.entities.account import Account
from wizishop.mixin import ClientMixin
from wizishop.synchronous.products import ProductsResource
from wizishop.synchronous.skus import SkusResource
from wizishop.types import QueryParams


class WiziShopClient(ClientMixin):
    def __init__(self, http_client: httpx2.Client, account: Account) -> None:
        self._http_client = http_client
        self.account = account
        self.headers = {"Authorization": f"Bearer {account.token}"}

        self.products = ProductsResource(self)
        self.skus = SkusResource(self)

    @classmethod
    def create(
        cls,
        username: str,
        password: str,
        http_client: httpx2.Client,
    ) -> WiziShopClient:
        account = cls._get_account(
            username=username,
            password=password,
            http_client=http_client,
        )
        return cls(http_client=http_client, account=account)

    @classmethod
    def _get_account(
        cls,
        username: str,
        password: str,
        http_client: httpx2.Client,
    ) -> Account:
        with cls._handle_response():
            response = http_client.post(
                f"{cls.BASE_URL}/auth/login",
                json={"username": username, "password": password},
            )
            response.raise_for_status()
            result = response.json()

        return cls._handle_validation(result, response_model=Account)

    def request(
        self,
        method: str,
        url: str,
        *,
        params: QueryParams | None = None,
        json: JsonValue | None = None,
    ) -> JsonValue:
        with self._handle_response():
            response = self._http_client.request(
                method,
                url,
                params=params,
                json=json,
                headers=self.headers,
            )
            response.raise_for_status()
            return cast(JsonValue, response.json())

    def send(self, method: str, url: str) -> None:
        with self._handle_response():
            response = self._http_client.request(method, url, headers=self.headers)
            response.raise_for_status()
