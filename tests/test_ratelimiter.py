import asyncio

import pytest

from prod_async_fetcher.rate_limiter import RateLimiter


def test_rejects_non_positive_rate():
    with pytest.raises(ValueError):
        RateLimiter(0)


@pytest.mark.asyncio
async def test_interval_is_inverse_of_rate():
    limiter = RateLimiter(4)
    assert limiter.interval == 0.25


@pytest.mark.asyncio
async def test_hosts_have_independent_schedules():
    limiter = RateLimiter(2)
    await limiter.acquire("a.example")
    await limiter.acquire("b.example")
    assert set(limiter.next_req) == {"a.example", "b.example"}


@pytest.mark.asyncio
async def test_concurrent_acquisitions_share_one_host_lock():
    limiter = RateLimiter(10000)
    await asyncio.gather(*(limiter.acquire("same.example") for _ in range(10)))
    assert "same.example" in limiter.locks
