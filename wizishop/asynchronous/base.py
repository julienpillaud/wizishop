import asyncio
from typing import cast

import httpx2
from pydantic import JsonValue

from wizishop.asynchronous.products import AsyncProductsResource
from wizishop.asynchronous.skus import AsyncSkusResource
from wizishop.entities.account import Account
from wizishop.mixin import ClientMixin
from wizishop.types import QueryParams


class AsyncWiziShopClient(ClientMixin):
    def __init__(
        self,
        http_client: httpx2.AsyncClient,
        account: Account,
        max_concurrency: int = 100,
    ) -> None:
        self._http_client = http_client
        self._semaphore = asyncio.Semaphore(max_concurrency)
        self.account = account
        self.headers = {"Authorization": f"Bearer {account.token}"}

        self.products = AsyncProductsResource(self)
        self.skus = AsyncSkusResource(self)

    @classmethod
    async def create(
        cls,
        username: str,
        password: str,
        http_client: httpx2.AsyncClient,
        max_concurrency: int = 100,
    ) -> AsyncWiziShopClient:
        account = await cls._get_account(
            username=username,
            password=password,
            http_client=http_client,
        )
        return cls(
            http_client=http_client,
            account=account,
            max_concurrency=max_concurrency,
        )

    @classmethod
    async def _get_account(
        cls,
        username: str,
        password: str,
        http_client: httpx2.AsyncClient,
    ) -> Account:
        with cls._handle_response():
            response = await http_client.post(
                f"{cls.BASE_URL}/auth/login",
                json={"username": username, "password": password},
            )
            response.raise_for_status()
            result = response.json()

        return cls._handle_validation(result, response_model=Account)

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

    async def send(self, method: str, url: str) -> None:
        async with self._semaphore:
            with self._handle_response():
                response = await self._http_client.request(
                    method,
                    url,
                    headers=self.headers,
                )
                response.raise_for_status()
