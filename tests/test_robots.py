import asyncio

import httpx
import pytest

from prod_async_fetcher.robots import RobotChecker, RobotsGroup, RobotsRule

# from prod_async_fetcher.config import Config


@pytest.mark.asyncio
async def test_rules_allow_disallow_wildcards_and_precedence(config):
    body = """User-agent: *
Disallow: /private/
Allow: /private/public/
Disallow: /*.pdf$
"""

    async def handler(req):
        return httpx.Response(200, text=body, request=req)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        checker = RobotChecker(client, config)
        assert not await checker.is_allowed("https://example.test/private/")
        assert await checker.is_allowed("https://example.test/private/public/")
        assert not await checker.is_allowed("https://example.test/file.pdf")
        assert await checker.is_allowed("https://example.test/file.pdf/archive")


@pytest.mark.asyncio
async def test_robots_rules_are_cached_per_origin(config):
    calls = 0

    async def handler(req):
        nonlocal calls
        calls += 1
        return httpx.Response(200, text="User-agent: *\nDisallow: /x", request=req)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        checker = RobotChecker(client, config)
        await checker.is_allowed("https://example.test/x")
        await checker.is_allowed("https://example.test/y")
        assert calls == 1


@pytest.mark.asyncio
async def test_concurrent_first_checks_fetch_robots_once(config):
    calls = 0

    async def handler(req):
        nonlocal calls
        calls += 1
        return httpx.Response(
            200, text="User-agent: *\nDisallow: /private", request=req
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        checker = RobotChecker(client, config)
        await asyncio.gather(
            checker.is_allowed("https://example.test/private/a"),
            checker.is_allowed("https://example.test/private/b"),
        )
        assert calls == 1


@pytest.mark.asyncio
async def test_4xx_robots_response_allows_crawling(config):
    async def handler(req):
        return httpx.Response(404, request=req)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        checker = RobotChecker(client, config)
        assert await checker.is_allowed("https://example.test/anything")


@pytest.mark.asyncio
async def test_5xx_robots_response_fails_closed(config):
    async def handler(req):
        return httpx.Response(503, request=req)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        checker = RobotChecker(client, config)
        assert not await checker.is_allowed("https://example.test/anything")


@pytest.mark.asyncio
async def test_user_agent_specific_group_takes_precedence(config):
    groups = [
        RobotsGroup(["*"], [RobotsRule("/all", False)]),
        RobotsGroup(["prodasyncfetcher"], [RobotsRule("/all", True)]),
    ]
    checker = RobotChecker(None, config)
    selected = checker.select_rules(groups)
    assert selected == [RobotsRule("/all", True)]
