from collections.abc import AsyncIterator, Iterator

import httpx2
import pytest
from pydantic import JsonValue
from pydantic_settings import BaseSettings, SettingsConfigDict

from tests.server import FakeWiziShop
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
    return WiziShopClient.create(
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
    return await AsyncWiziShopClient.create(
        username=settings.username,
        password=settings.password,
        http_client=ahttp_client,
    )


@pytest.fixture
def product() -> JsonValue:
    return {
        "id": 3370,
        "sku": "01a17da2dfe0771d9456b831128293a0",
        "name": "TEST",
        "tax": 20,
        "price_tax_excluded": 4.58,
        "quantity": 0,
        "visible": False,
        "status": "hidden",
        "product_advanced_option": {
            "badge_id": None,
            "scheduled": {"product_display_status": 0},
            "bundle": False,
        },
    }


@pytest.fixture
def server() -> FakeWiziShop:
    return FakeWiziShop(
        account={"account_id": 1, "default_shop_id": 151900, "token": "fake-token"}
    )


@pytest.fixture
def fake_client(server: FakeWiziShop) -> Iterator[WiziShopClient]:
    transport = httpx2.MockTransport(server.handle)
    with httpx2.Client(transport=transport) as http_client:
        yield WiziShopClient.create(
            username="fake",
            password="fake",
            http_client=http_client,
        )


@pytest.fixture
async def afake_client(server: FakeWiziShop) -> AsyncIterator[AsyncWiziShopClient]:
    transport = httpx2.MockTransport(server.handle)
    async with httpx2.AsyncClient(transport=transport) as http_client:
        yield await AsyncWiziShopClient.create(
            username="fake",
            password="fake",
            http_client=http_client,
        )
