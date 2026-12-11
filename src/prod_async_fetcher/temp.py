import asyncio
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone

from prod_async_fetcher.models import Page, Status
from prod_async_fetcher.processing import process_page


async def test():
    html = """
    <html>
        <head>
            <title>Async Python</title>
        </head>
        <body>
            <h1>Learning Async</h1>
            <p>Python supports asynchronous programming.</p>
        </body>
    </html>
    """

    page = Page(
        url="https://example.com",
        attempts=1,
        fetched_at=datetime.now(timezone.utc),
        status=Status.OK,
        html=html,
    )

    with ProcessPoolExecutor(max_workers=4) as pool:
        processed = await process_page(page, pool)

    print(processed)
    print("HTML:", processed.html)
    print("Title:", processed.title)
    print("Text:", processed.text)
    print("Word count:", processed.word_count)


if __name__ == "__main__":
    asyncio.run(test())
