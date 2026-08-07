from collections.abc import AsyncIterator

import httpx2
import pytest
from pydantic_settings import BaseSettings, SettingsConfigDict

from wizishop import AsyncWiziShopClient, WiziShopClient


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    username: str
    password: str


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()


@pytest.fixture(scope="session")
def http_client() -> httpx2.Client:
    return httpx2.Client(timeout=10)


@pytest.fixture(scope="session")
def client(settings: Settings, http_client: httpx2.Client) -> WiziShopClient:
    return WiziShopClient(
        username=settings.username,
        password=settings.password,
        http_client=http_client,
    )


@pytest.fixture(scope="session")
async def ahttp_client() -> AsyncIterator[httpx2.AsyncClient]:
    async with httpx2.AsyncClient(timeout=10) as client:
        yield client


@pytest.fixture(scope="session")
async def aclient(
    settings: Settings,
    ahttp_client: httpx2.AsyncClient,
) -> AsyncWiziShopClient:
    return AsyncWiziShopClient(
        username=settings.username,
        password=settings.password,
        http_client=ahttp_client,
    )
