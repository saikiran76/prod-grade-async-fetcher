from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from multiprocessing import get_context

import pytest

from prod_async_fetcher.models import Page, Status
from prod_async_fetcher.processing import process_page


def raw_page(
    status=Status.OK,
    html="<html><head><title>Title</title></head><body><p>Hello world</p></body></html>",
):
    return Page(
        url="https://example.test",
        attempts=1,
        fetched_at=datetime.now(timezone.utc),
        status=status,
        html=html,
    )


@pytest.mark.asyncio
async def test_process_page_extracts_content_in_process_pool():
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        result = await process_page(raw_page(), pool)
    assert result.title == "Title"
    assert result.text == "Hello world"
    assert result.word_count == 2
    assert result.html is None


@pytest.mark.asyncio
async def test_non_ok_page_is_returned_unchanged():
    page = raw_page(status=Status.HTTP_ERROR)
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        result = await process_page(page, pool)
    assert result is page


@pytest.mark.asyncio
async def test_ok_page_without_html_is_returned_unchanged():
    page = raw_page(html=None)
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        result = await process_page(page, pool)
    assert result is page
