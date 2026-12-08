import asyncio
import httpx
import pytest
from prod_async_fetcher.config import Config
from prod_async_fetcher.fetcher import Fetcher

@pytest.mark.asyncio
async def test_fetch_semaphore_caps_simultaneous_requests():
    active = 0
    peak = 0
    async def handler(req):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.03)
        active -= 1
        return httpx.Response(200, request=req)

    config = Config(concurrency=2, requests_per_sec_per_host=100000,
                    timeout_secs=2, max_attempts=1)
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    fetcher = Fetcher(config, client=client)
    try:
        await asyncio.gather(*[
            fetcher.fetch_response_retry(f"https://host{i}.test/")
            for i in range(6)
        ])
        assert peak <= config.concurrency
        assert peak == 2
    finally:
        await client.aclose()
