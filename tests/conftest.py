from collections.abc import AsyncIterator, Iterator

import pytest
import pytest_asyncio
from pydantic_settings import BaseSettings, SettingsConfigDict

from wizishop import AsyncWiziShopClient, WiziShopClient


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        frozen=True,
        env_file=".env",
    )

    username: str
    password: str


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()  # ty: ignore[missing-argument]


@pytest.fixture(scope="session")
def client(settings: Settings) -> Iterator[WiziShopClient]:
    with WiziShopClient(
        username=settings.username,
        password=settings.password,
    ) as client:
        yield client


@pytest_asyncio.fixture(scope="session")
async def aclient(settings: Settings) -> AsyncIterator[AsyncWiziShopClient]:
    async with AsyncWiziShopClient(
        username=settings.username,
        password=settings.password,
    ) as client:
        yield client
