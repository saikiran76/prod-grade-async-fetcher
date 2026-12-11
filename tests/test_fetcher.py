# import asyncio
import httpx
import pytest

# from prod_async_fetcher.config import Config
from prod_async_fetcher.fetcher import Fetcher
from prod_async_fetcher.models import Status

ROBOTS_ALLOW_ALL = "User-agent: *\n"


@pytest.mark.asyncio
async def test_html_response_to_raw_page(config):
    async def handler(req):
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text=ROBOTS_ALLOW_ALL, request=req)
        return httpx.Response(
            200,
            text="<html><title>T</title><body>Hello</body></html>",
            headers={"content-type": "text/html"},
            request=req,
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        async with Fetcher(config, client=client) as fetcher:
            page = await fetcher.fetch_response("https://example.test/")
            assert page.status == Status.OK
            assert page.html is not None
            assert page.attempts == 1


@pytest.mark.asyncio
async def test_non_html_response_is_not_processed(config):
    async def handler(req):
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text=ROBOTS_ALLOW_ALL, request=req)
        return httpx.Response(
            200, text="plain text", headers={"content-type": "text/plain"}, request=req
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        async with Fetcher(config, client=client) as fetcher:
            page = await fetcher.fetch_response("https://example.test/file")
            assert page.status == Status.NOT_HTML
            assert page.html is None


@pytest.mark.asyncio
async def test_http_error_is_classified(config):
    async def handler(req):
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text=ROBOTS_ALLOW_ALL, request=req)
        return httpx.Response(404, request=req)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        async with Fetcher(config, client=client) as fetcher:
            page = await fetcher.fetch_response("https://example.test/missing")
            assert page.status == Status.HTTP_ERROR


@pytest.mark.asyncio
async def test_blocked_by_robots_skips_target_request(config):
    requested = []

    async def handler(req):
        requested.append(req.url.path)
        if req.url.path == "/robots.txt":
            return httpx.Response(
                200, text="User-agent: *\nDisallow: /private", request=req
            )
        return httpx.Response(
            200,
            text="should not fetch",
            headers={"content-type": "text/html"},
            request=req,
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        async with Fetcher(config, client=client) as fetcher:
            page = await fetcher.fetch_response("https://example.test/private/data")
            assert page.status == Status.BLOCKED_BY_ROBOTS
            assert page.attempts == 0
            assert requested == ["/robots.txt"]


@pytest.mark.asyncio
async def test_retry_status_then_success(monkeypatch, config):
    calls = 0

    async def handler(req):
        nonlocal calls
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text=ROBOTS_ALLOW_ALL, request=req)
        calls += 1
        return httpx.Response(
            503 if calls == 1 else 200,
            text="ok",
            headers={"content-type": "text/html"},
            request=req,
        )

    async def no_sleep(_):
        return None

    monkeypatch.setattr("prod_async_fetcher.fetcher.asyncio.sleep", no_sleep)
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        async with Fetcher(config, client=client) as fetcher:
            page = await fetcher.fetch_response("https://example.test/")
            assert page.status == Status.OK
            assert page.attempts == 2
            assert calls == 2


@pytest.mark.asyncio
async def test_retryable_http_exhaustion_remains_http_error(monkeypatch, config):
    async def handler(req):
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text=ROBOTS_ALLOW_ALL, request=req)
        return httpx.Response(503, request=req)

    async def no_sleep(_):
        return None

    monkeypatch.setattr("prod_async_fetcher.fetcher.asyncio.sleep", no_sleep)
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        async with Fetcher(config, client=client) as fetcher:
            page = await fetcher.fetch_response("https://example.test/")
            assert page.status == Status.HTTP_ERROR
            assert page.attempts == config.max_attempts


@pytest.mark.asyncio
async def test_injected_client_remains_open_after_fetcher_context(config):
    async def handler(req):
        return httpx.Response(200, text=ROBOTS_ALLOW_ALL, request=req)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    async with Fetcher(config, client=client):
        pass
    assert not client.is_closed
    await client.aclose()


@pytest.mark.asyncio
async def test_fetcher_requires_active_client(config):
    fetcher = Fetcher(config)
    with pytest.raises(RuntimeError, match="No active client"):
        await fetcher.fetch_response("https://example.test/")


@pytest.mark.asyncio
async def test_transport_error_exhaustion_returns_network_error(monkeypatch, config):
    async def handler(req):
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text=ROBOTS_ALLOW_ALL, request=req)
        raise httpx.ConnectError("connection failed", request=req)

    async def no_sleep(_):
        return None

    monkeypatch.setattr("prod_async_fetcher.fetcher.asyncio.sleep", no_sleep)
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        async with Fetcher(config, client=client) as fetcher:
            page = await fetcher.fetch_response("https://example.test/")
            assert page.status == Status.NETWORK_ERROR
            assert page.attempts == config.max_attempts
