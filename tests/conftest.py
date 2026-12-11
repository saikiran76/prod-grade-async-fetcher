import httpx
import pytest

from prod_async_fetcher.config import Config


@pytest.fixture
def config():
    return Config(
        concurrency=2, requests_per_sec_per_host=10000, timeout_secs=2, max_attempts=3
    )


@pytest.fixture
def make_client():
    clients = []

    def factory(handler):
        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        clients.append(client)
        return client

    yield factory
    # Async clients are closed explicitly by async tests; this fixture only tracks construction.
